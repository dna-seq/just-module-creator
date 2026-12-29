"""ESSENTIALS — the offline authoring loop, present in every mode.

Scaffold, learn a table, lint rows, validate, compile, then check what you
shipped is what you meant (``module_signature``, ``verify_artifact``). Nothing
here touches the network and nothing here invents a value: every schema answer
is generated from the live pydantic models in ``just-dna-format``, so it cannot
drift from what the compiler accepts.

``authoring_reference`` lives here rather than behind the mode flag because the
guidelines tell an agent to call it — a rule pointing at a tool the default tier
does not have is a rule that gets ignored.
"""

from __future__ import annotations

import csv
import json
import os
from collections import Counter
from collections.abc import Mapping
from dataclasses import asdict
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path
from typing import get_args, get_origin

from anyio.to_thread import run_sync
from fastmcp import Context, FastMCP
from fastmcp.exceptions import ToolError
from fastmcp.server.elicitation import (
    AcceptedElicitation,
    CancelledElicitation,
    parse_elicit_response_type,
)
from just_dna_compiler import compiler, draft, hints, scaffold
from just_dna_enricher.derivation_records import rederive_reasons
from just_dna_format import base, layout, reference
from just_dna_format.integrity import IntegrityError, verify_manifest
from just_dna_format.manifest import ModuleManifest, read_manifest
from just_dna_format.spec import ModuleSpecConfig, StudyRow, extract_pmids
from just_dna_registry.specfiles import RECOGNIZED_SPEC_FILES
from mcp.shared.exceptions import MCPError
from mcp.types import ClientCapabilities, ElicitationCapability, ToolAnnotations
from mcp_types import ElicitRequest, ElicitRequestFormParams, ElicitResult, InputRequiredResult
from pydantic import BaseModel

from just_module_creator import audit, authored_checks, dryrun, logscan, species, trace
from just_module_creator.logging_setup import get_logger
from just_module_creator.models import (
    AuditReport,
    ClosureResult,
    CompileReport,
    DecisionStated,
    LintResult,
    LogFinding,
    LogReview,
    MachineTableDescription,
    ScaffoldResult,
    SignatureResult,
    SpecBlock,
    SpecFileDescription,
    StudyFact,
    StudyFacts,
    TableDescription,
    TableKind,
    TableList,
    TableRequirements,
    TemplateResult,
    TracedDecision,
    TracedRow,
    TraceReport,
    ValidationReport,
    VerifyResult,
)
from just_module_creator.settings import Settings
from just_module_creator.tools._shared import (
    built_with,
    compile_pinned,
    jsonable,
    known_kind,
    narrate,
    on_modern_wire,
    resolve_dir,
    schema_versions,
    to_alterations,
    to_findings,
)
from just_module_creator.tools.refresh import REWRITTEN_WHOLE

log = get_logger()

# What one row of each kind is *about*. The key half used to live here too, and does not
# any more.
#
# **The subject half is the one deliberate exception to "never hardcode a schema
# fact"**: it answers "which table?", a question the schema cannot answer because it
# is about intent rather than structure. Column lists, vocabularies and requirements
# all still come from the models.
#
# **The key half is GENERATED as of upstream 0.6.5** — our `S48`, their RM113.
# `hints.key_fields(csv)` returns a `TableKey`: the columns two rows collide on, the
# `rule` that decides what a collision even is, the columns the compiler stamps, and a
# fallback key for the one kind that has two levels. It answers for the machine-produced
# sidecars too, so `describe_machine_table` gets the same route, and it reads each
# model's own `_KEY_FIELDS` — the same source `draft.natural_key` reads, so the two
# cannot drift by construction rather than by agreement.
#
# The hand-kept tuple that stood here under RM10 is what the report was about: it named
# `modifier_cn` for all of 0.6, after upstream deprecated that column at 0.6.0. Its
# guard (`test_every_documented_key_column_is_a_live_undeprecated_field`) retires with
# it, subsumed by upstream's own.
_SUBJECTS: dict[str, str] = {
    "variants.csv": "one variant + one genotype",
    "studies.csv": (
        "one paper and what it says — about a variant, or about a threshold or the "
        "module itself, since 0.6 lets a study row name no variant at all"
    ),
    "haplotypes.csv": "which variants make up a named allele",
    "haplotype_open_positions.csv": "where a named allele accepts more than one base",
    "allele_function.csv": "what a named allele does",
    "diplotypes.csv": "a pair of alleles (in trans)",
    "pharm_variants.csv": "one variant + one drug",
    "activity_phenotype.csv": "a metabolizer activity-score range",
    "copynumbers.csv": "a copy-number range",
    "repeat_alleles.csv": "a repeat-count range",
    "heteroplasmy.csv": "an mtDNA heteroplasmy-fraction range",
    "pgs.csv": "a published polygenic score",
    # Draftable as of upstream 0.12 (RM542, prediction models).
    "model_terms.csv": "one term of a scored model's equation (a counted allele and its weight)",
    "score_references.csv": "one published statistic of a score in a reference population",
    # Draftable as of upstream 0.5.4: the one fact sidecar a human writes, and the
    # only table the compile licence gate reads. `licensing.csv` is its 0.6 spelling;
    # `sources.csv` is the deprecated one and inherits this entry rather than
    # repeating it, so the two can never describe themselves differently.
    "licensing.csv": "the terms one source's data came under",
    # Draftable as of upstream 0.7 (RM124). It is the odd one in this map: every other
    # entry names a biological or bibliographic subject, and this one names a *decision*
    # — which derived cell the author judged wrong, and what it should read instead. It
    # is authored, its `reason` is required, and it is the only authored table whose
    # rows are about another table's rows.
    "overrides.csv": (
        "one correction to one derived cell — which table, which row, which column, "
        "and why the author overrode it"
    ),
    # Draftable as of upstream 0.8 (RM28, RM335).
    "meta.csv": (
        "a combination of other rows whose joint finding replaces theirs, per trait, "
        "and optionally per sex or drug"
    ),
    "model_organisms.csv": (
        "one model-organism lifespan finding about a human gene; annotation only, it "
        "reaches no weight"
    ),
    # Authored as of upstream 0.15 (RM688).
    "sv_extents.csv": (
        "how exactly a paper placed one structural allele of a variants.csv row: its start "
        "and length ranges, and whether a larger call containing it counts"
    ),
}


#: Each part `verify_artifact` may hash past the artifact, and the `verify_manifest` switch
#: that hashes it. Upstream raises at the first mismatch, in its own order, so a part is
#: reported checked only once a call that hashed it has returned (F250).
_VERIFY_SWITCHES = {
    "inputs": "check_inputs",
    "logs": "check_logs",
    "derived": "check_derived",
    "provenance": "check_provenance",
    "logo": "check_logo",
    "readme": "check_readme",
}


#: The parts the manifest records as a list of files; the others are one file each.
_LISTED_PARTS = ("inputs", "derived", "logs")


def _verify_coverage(target: Path, manifest: object) -> tuple[str, dict[str, str], dict[str, str]]:
    """The artifact's label, each other part on disk (part → label), and what the
    manifest records that is absent (F244). Read off the manifest, never a list here."""
    parts: dict[str, str] = {}
    not_checked: dict[str, str] = {}
    files = list(getattr(getattr(manifest, "artifact", None), "files", None) or [])
    artifact_label = f"artifact files ({len(files)}) and artifact.digest"
    for part in _LISTED_PARTS:
        entries = list(getattr(manifest, part, None) or [])
        if not entries:
            continue
        present = [e for e in entries if (target / e.name).is_file()]
        if present:
            parts[part] = f"{part} ({len(present)} of {len(entries)} on disk)"
        missing = len(entries) - len(present)
        if missing and part != "inputs":
            not_checked[part] = f"{missing} of {len(entries)} not in this directory, so not hashed"
        elif missing and not present:
            not_checked[part] = (
                f"none of the {len(entries)} is in this directory: a local compile's output "
                "holds none (they stay in the spec directory); registry_download fetches them"
            )
    for part in ("readme", "logo"):
        entry = getattr(manifest, part, None)
        if entry is None:
            continue
        if (target / entry.name).is_file():
            parts[part] = part
        else:
            not_checked[part] = f"{entry.name} is recorded and not in this directory"
    provenance = getattr(manifest, "provenance", None)
    if provenance is not None and getattr(provenance, "file", None):
        if (target / provenance.file).is_file():
            parts["provenance"] = "provenance"
        else:
            not_checked["provenance"] = f"{provenance.file} is recorded and not in this directory"
    not_checked["identity"] = (
        "canonical_id, curator, authors and the rest of the manifest are in no hash; a "
        "signature covers artifact.digest only"
    )
    return artifact_label, parts, not_checked


def _subject_for(name: str) -> str:
    """What one row of this kind is about, following a deprecated spelling to its own.

    `draft.DRAFTABLE` lists both `sources.csv` and `licensing.csv` in 0.6 and backs
    them with one model, so answering "which table?" twice would be answering it
    twice differently the first time somebody edits one line. Which spelling is
    which is upstream's fact, read from `layout`, not restated here.
    """
    canonical = layout.preferred_spelling(name)
    return _SUBJECTS.get(canonical, _SUBJECTS.get(name, "(see describe_table)"))


def _key_for(name: str) -> tuple[str, str | None]:
    """What an append collides on, rendered, and the rule that decides a collision.

    Both halves come from `hints.key_fields`. `None` — a kind that declares no key —
    is passed through as "no declared key" rather than guessed at, and the rule is
    returned beside the columns because on a binning kind the columns are a GROUP key
    and equality is not the duplicate rule at all.
    """
    key = hints.key_fields(name)
    if key is None:
        return "(no declared key)", None
    columns = f"({', '.join(key.columns)})"
    if key.fallback:
        columns += f", or ({', '.join(key.fallback)}) on a row that has no {key.columns[0]}"
    return columns, key.rule


_COMPOSITION_NOTE = (
    "A module composes from optional table kinds: module_spec.yaml is the only "
    "always-present file — it is not a table and describe_spec_file answers it — "
    "and at least one recognised table must exist. "
    "studies.csv is required IFF variants.csv is present. A PGx/PRS/binning "
    "module carries only its own tables and no variants.csv — never add an empty "
    "table to keep another company. It may still carry studies.csv, and often "
    "should: since 0.6 a study row may name no variant, so it can ground a bin "
    "threshold or the module itself, and a binning table whose thresholds are "
    "grounded nowhere is reported at compile. Where a kind carries `preferred`, "
    "the two spellings are one table: write to whichever is already there, create "
    "only the preferred one, and never both — a module carrying both is refused, "
    "because two copies of a hand-editable fact table are two claims and picking "
    "one would discard somebody's curation silently."
)

# The machine-produced tables: the fact sidecars plus `resolution.csv`.
#
# **Derived from the compiler's own loader roster**, as of upstream 0.6.5 — our `S47`,
# their RM112. `hints.DERIVED_TABLE_MODELS` is `compiler._FACT_TABLES` published rather
# than restated, keyed on the filename and carrying the row model, and
# `hints.derived_model_for(csv)` is its lookup. So a fact table upstream adds arrives
# here with its model attached and needs no edit, which is what the hand-kept map this
# replaces could not do: it went stale as a four-item literal while 0.6 shipped three
# new fact tables, and the roster then had to be borrowed from a *third* package
# (`just_dna_registry.specfiles`) to grow by itself while the models stayed by hand.
# One source now, and it is the loader's.
#
# **The licensing carve-out is derived, not special-cased.** Upstream's map answers both
# spellings of the licence table with `SourceRow`, because the compiler fact-hashes it
# like any other sidecar. Here it is a table kind: it is in `draft.DRAFTABLE`, a human
# writes it, and it has a template and a linter — so subtracting the draftable kinds
# takes it out of this roster, and a table upstream makes hand-authorable moves across
# the same way without an edit.
_PRODUCED_MODELS: dict[str, type[BaseModel]] = {
    csv_name: model
    for csv_name, model in sorted(hints.DERIVED_TABLE_MODELS.items())
    if csv_name not in draft.DRAFTABLE
}

#: The same roster as names, for the surfaces that list it rather than describe it.
_PRODUCED_CSVS: tuple[str, ...] = tuple(_PRODUCED_MODELS)


#: `module_spec.yaml`, from the constant held by the code that creates it rather than
#: as a literal. The authored DSL has exactly one legal name in exactly one legal place
#: — upstream's `layout` docstring says so and that asymmetry is deliberate — so there
#: is no spelling question here of the kind `licensing.csv` has.
_SPEC_FILE = scaffold.MODULE_SPEC

_SPEC_REDIRECT = (
    f"{_SPEC_FILE} is the module's spec FILE, not a table kind: it is YAML, it holds nested "
    f"blocks rather than rows, and nothing about it has columns, a row key or a per-column "
    f"cross-check. Call describe_spec_file() for its top-level keys and every block it carries "
    f"— `weighting:`, `authorship:`, `module:` and the rest — generated from the same live "
    f"models as every other schema answer here. scaffold_module writes the file itself."
)


def _refuse_spec_file(csv_name: str) -> None:
    """Redirect the spec file to the route that answers it, before anything calls it unknown.

    The four authoring routes here take a *table kind*, and `module_spec.yaml` reaching one
    of them is a reader asking a reasonable question at the wrong door — the same situation
    as a machine-produced sidecar, which `_shared.known_kind` already redirects. Left to
    fall through, it arrived as *"Unknown table kind 'module_spec.yaml'"* followed by a list
    of CSV kinds: false, and it sent the reader to `authoring_reference`, which answers in
    164k characters and has to be grepped for three field names.
    """
    if csv_name.strip() == _SPEC_FILE:
        raise ToolError(_SPEC_REDIRECT)


def _spec_block_models(model: type[BaseModel]) -> dict[str, tuple[type[BaseModel], bool]]:
    """Which of a model's authored fields open a nested block, and whether the key repeats.

    Read off the live annotations, so a block upstream adds or removes moves here with it.
    `list[Contribution]` and `GenePanelSpec | None` both arrive as their inner model — the
    repetition is the part worth reporting, because a single mapping under `authorship:` is
    the wrong shape rather than a missing field.
    """
    found: dict[str, tuple[type[BaseModel], bool]] = {}
    for name in base.authored_field_names(model):
        annotation = model.model_fields[name].annotation
        repeated = get_origin(annotation) is list
        for candidate in (annotation, *get_args(annotation)):
            if isinstance(candidate, type) and issubclass(candidate, BaseModel):
                found[name] = (candidate, repeated)
    return found


def _spec_blocks(
    model: type[BaseModel],
    described: Mapping[str, object],
    prefix: str = "",
    seen: frozenset[type[BaseModel]] = frozenset(),
) -> list[SpecBlock]:
    """Every block reachable from `model`, depth-first, keyed by its dotted YAML path.

    Recursive although the spec is one level deep today: the walk is the same length
    either way, and a block that grows a sub-block would otherwise be reported as a field
    of an unknown type. `seen` guards a model that reaches itself.
    """
    blocks: list[SpecBlock] = []
    for key, (nested, repeated) in _spec_block_models(model).items():
        if nested in seen:
            continue
        fields = described.get(nested.__name__)
        if fields is None:
            # Refused rather than reported as a block with no fields: an empty field list
            # reads as "this block takes nothing", which is the opposite of the truth.
            raise ToolError(
                f"{prefix}{key} opens a {nested.__name__} block that "
                f"just_dna_format.reference.authoring_reference() does not describe, so its "
                f"fields cannot be generated. This is an upstream registration gap — report it "
                f"rather than writing the block from memory."
            )
        blocks.append(
            SpecBlock(
                key=f"{prefix}{key}",
                model=nested.__name__,
                repeated=repeated,
                category=base.field_category(model, key),
                description=model.model_fields[key].description,
                fields=jsonable(fields),
            )
        )
        blocks.extend(
            _spec_blocks(nested, described, prefix=f"{prefix}{key}.", seen=seen | {nested})
        )
    return blocks


_MACHINE_REFUSAL = (
    "An enricher pass writes this file and the compiler fact-hashes it into the "
    "artifact. Read it — for several of these facts this sidecar is the only place they "
    "exist in the module. The hazard in writing here is ATTRIBUTION, not authorship: the "
    "passes MERGE into what is already there rather than overwriting, so a value you type "
    "survives every later run, and the compile checks these rows for type and coherence "
    "while no check asks where a value came from. An unmarked cell of yours is therefore "
    "indistinguishable from a fetched one and is hashed as though the source had said it. "
    "So if you do write here, MARK IT: `source` is that marker, and it is upstream's own "
    "vocabulary — resolution.csv documents `manual` for exactly this, and a row marked "
    "that way is one refresh_sidecar can recognise and protect. Writing an unmarked cell "
    "is what to avoid; re-running a pass will not remove one, because the merge keeps it. "
    "Prefer fixing the input where the input is what is wrong. licensing.csv is the one "
    "fact sidecar authored outright, and describe_table answers it."
)

#: F253: the refusal above was given for every sidecar, so under the concordance pair it
#: told an author to mark a hand row with a `source` column those tables do not have, in
#: a file `enrich_module` replaces whole. These two get their own sentence; the set is
#: `refresh.REWRITTEN_WHOLE`, held against upstream's writer by a test.
_REWRITTEN_WHOLE_REFUSAL = (
    "An enricher pass writes this file and the compiler fact-hashes it into the artifact. "
    "Read it; do not write in it. Unlike the other sidecars it is rewritten whole rather "
    "than merged: every enrich_module run that consults an authority replaces it, so a row "
    "you type here is gone after the next run, whatever its `authority` or status says, "
    "and the table has no `source` column to mark one with (strict validate refuses an "
    "extra column). Your judgement about a contested subject goes in `overrides.csv`, "
    "against this table, where it survives and the compile reads it."
)


def _machine_refusal(csv_name: str) -> str:
    """The refusal for one produced table: merged tables and the rewritten pair differ."""
    if csv_name in REWRITTEN_WHOLE:
        return _REWRITTEN_WHOLE_REFUSAL
    return _MACHINE_REFUSAL


def _machine_kind(name: str) -> str:
    """Normalize a machine-produced table name, redirecting anything that is not one."""
    csv_name = name.strip()
    if not csv_name.endswith(".csv"):
        csv_name = f"{csv_name}.csv"
    if csv_name in _PRODUCED_MODELS:
        return csv_name
    if csv_name in draft.DRAFTABLE:
        raise ToolError(
            f"{csv_name} is YOURS to author, not machine-produced — call "
            f"describe_table({csv_name!r}) instead. It answers the columns, the requirements and "
            "which cells you must reason out independently, none of which apply to a produced "
            "table."
        )
    raise ToolError(
        f"Unknown table {name!r}. Machine-produced tables: {', '.join(_PRODUCED_CSVS)}. "
        f"Authored kinds are on describe_table."
    )


# F171. Upstream's strict refusal of a row left with no position says to "inject a complete
# Ensembl reference (ensembl_cache=) or compile without strict" (0.11; compiler RM584 drops
# that clause, so the step says what this tool takes, not what `errors` said). This server takes
# neither: `compile_module` pins `ensembl_cache=None` (module-compile, "the two traps"), and a
# plain compile ships a row the registry's strict compile refuses. The repair that exists
# here is placing the row with the network on. Matched on the refusal's own wording because
# upstream gives it no code; `tests/test_pipeline.py` drives the real compiler to produce it,
# so a reworded refusal fails that test instead of silently dropping this line. The anchor is
# `dryrun.UNPLACED_REFUSAL`, shared with `registry_check` (F284).
_UNPLACED_NEXT_STEP = (
    "This tool takes no Ensembl cache (`ensembl_cache=`), and a non-strict compile ships the "
    "rows the registry's strict compile refuses. Place them with the network on: "
    "`enrich_module` if the module has no `resolution.csv`, "
    '`refresh_sidecar(sidecar="resolution")` if it has one.'
    " An offline pass can leave a row unplaced that a live source places. A row still "
    "unplaced online is a curation decision: its rsID, or the row (module-curate)."
)


def _unplaced_next_step(errors: list[str]) -> str | None:
    """Our repair for upstream's strict unplaced-row refusal, or None when it did not fire."""
    return _UNPLACED_NEXT_STEP if any(dryrun.UNPLACED_REFUSAL in e for e in errors) else None


# F172. `record_decision`'s approval question, asked as an input request on the 2026-07-28 wire:
# the key the host's answer comes back under, and the yes/no form fastmcp builds for `bool`.
_APPROVAL = "approve_decision"
_APPROVE_TITLE = "Approve this wording"
_YES_NO = parse_elicit_response_type(bool, response_title=_APPROVE_TITLE).schema


def _seconds_since(stamp: str | None) -> float | None:
    """Seconds since an ISO-8601 UTC stamp the host echoed back; null when it echoed none usable."""
    if not stamp:
        return None
    try:
        asked = datetime.fromisoformat(stamp)
    except ValueError:
        return None
    if asked.tzinfo is None:
        return None
    waited = round((datetime.now(UTC) - asked).total_seconds(), 3)
    # The stamp is the host's echo: a time ahead of this clock is no wait, and not zero either.
    return waited if waited >= 0 else None


def _echo_if_it_differs(csv_text: str, csv_out: list[str]) -> str | None:
    """The loader's rows, or None when they hold exactly the caller's cells (F66).

    Compared cell by cell, row lengths included, so needless quoting alone withholds the
    echo while a repair upstream does not report (a short row padded) still returns it.
    A parse of ours that disagrees with the loader errs toward echoing.
    """
    echoed = "\n".join(csv_out)
    if list(csv.reader(csv_text.splitlines())) == list(csv.reader(echoed.splitlines())):
        return None
    return echoed


def _scoped_redundancy(csv_name: str, columns: set[str]) -> dict[str, str]:
    """Column -> the check that later reads it, saying so where that check never opens this table.

    A check is only as wide as the table it reads, and `REDUNDANCY_BEARING` is keyed on a bare
    column name: `clin_sig` on a binning kind used to be answered with the reason
    `verify_clin_sig` gives, and that checker takes `list[VariantRow]` and never sees the row.
    Right advice, false reason, and a false reason implies a green run was an agreement.
    `REDUNDANCY_BEARING_TABLES` (upstream 0.6.6, our `S59` / their RM123) scopes the EXPLANATION;
    an absent key means unscoped, which is the honest answer for more columns than not. The
    advice does not soften: nothing cross-examines the cell, so an independently authored value
    is more load-bearing here, not less.
    """
    out: dict[str, str] = {}
    for col, why in hints.REDUNDANCY_BEARING.items():
        if col not in columns:
            continue
        reads = hints.REDUNDANCY_BEARING_TABLES.get(col)
        if reads is None or csv_name in reads:
            out[col] = why
            continue
        out[col] = (
            f"{why} — but that checker does not read {csv_name}: it loads "
            f"{', '.join(sorted(reads))} only. Nothing cross-examines this column here, "
            "so an independent reading is the ONLY thing standing behind the cell."
        )
    return out


def register_essentials(mcp: FastMCP, settings: Settings) -> None:
    """Register the always-on authoring tools, a resource, and a prompt."""

    # ----------------------------------------------------------------- #
    # Logs, read before the catalog keeps them forever (RM25)
    # ----------------------------------------------------------------- #
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Review the logs before publishing", read_only_hint=True, idempotent_hint=True
        )
    )
    def review_logs(spec_dir: str) -> LogReview:
        """Show what is in this module's logs, because publishing them is permanent.

        `_collect_logs` runs on **every** compile with no flag and no opt-out: any
        `*.log` in a spec directory is copied into the artifact, hashed into the
        manifest and uploaded. A published version is immutable and `yank` delists
        without removing, so the first log nobody read stays in the catalog.

        That sweep is correct as designed — `logs/` exists to travel and to
        accumulate across versions. What was missing is anyone looking first.

        **It reports and never strips.** A log is a provenance record; editing one
        silently is the opposite of what it is for. A flagged log is often fine to
        publish, and that call is the author's.

        The question is deliberately narrow — *would the author be surprised to see
        this in the catalog?* — not "is this a secret". Real agent transcripts carry
        the full team system prompt, every model id and local upload paths; a
        hand-written run log carries none of that and comes back clean.
        """
        target = resolve_dir(spec_dir, settings)
        paths = logscan.logs_in(target)
        findings: list[LogFinding] = []
        total = 0
        for path in paths:
            total += path.stat().st_size
            findings.extend(
                LogFinding(
                    log=str(path.relative_to(target)),
                    kind=flag.kind,
                    line=flag.line,
                    detail=flag.detail,
                )
                for flag in logscan.scan_file(path)
            )
        return LogReview(
            spec_dir=str(target),
            logs=[str(p.relative_to(target)) for p in paths],
            total_bytes=total,
            findings=findings,
            note=(
                "No logs found — nothing would be swept into the artifact."
                if not paths
                else (
                    f"{len(paths)} log(s), {total} bytes, all of which travel to the catalog on "
                    f"publish. {len(findings)} finding(s). Nothing was changed and nothing is "
                    "refused: a flagged log may still be the right thing to publish, and an "
                    "unflagged one is not thereby approved — only a person can decide that."
                )
            ),
        )

    # ----------------------------------------------------------------- #
    # What the module already knows about its own studies (RM22)
    # ----------------------------------------------------------------- #
    # Why it exists: before it, nothing surfaced the Catalog's cohort, and a published
    # module carried "Nagel M et al. — GWAS Catalog GCST006941" in every `population`
    # cell, a citation label where the cohort belonged, written by an author who had the
    # answer in the next file over. Why it never writes: `population` is not
    # redundancy-bearing, so filling it would make no check vacuous; the reason is that a
    # study's cohorts arrive as one joined string and which applies to a row is judged.
    # Since 0.10 `studies.csv` also has a coded `ancestry` (F206): its description is read
    # from the live `StudyRow`, never restated here, and no mapping from the Catalog's
    # prose to its codes is ours to hold.
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Study facts already in this module", read_only_hint=True, idempotent_hint=True
        )
    )
    def study_facts(spec_dir: str) -> StudyFacts:
        """Per-study facts the GWAS pass already wrote into this module's `gwas_effects.csv`.

        **The Catalog's cohort, for the studies your rows cite.** `studies.csv` has two
        columns for it: `population`, free text for the cohort, and `ancestry`, coded
        (the `note` quotes its live description). The Catalog's `ancestry` is free text,
        not those codes: translating it is yours. `joined_pmids` says how many of
        `studies.csv`'s PMIDs the GWAS studies cover — often none, when the module cites
        clinical papers rather than GWAS. Rows the Catalog answered `not_found` are no
        study, and are counted in `not_found_rows`.

        **Surfaced, never written**: a study often carries several cohorts in one joined
        string, and which belongs to a given row is a judgement. A null `ancestry` means
        the pass ran with `study_facts` off or the Catalog published none, never that the
        cohort is unknown, and never a reason to write a citation label into the column.
        """
        target = resolve_dir(spec_dir, settings)
        path = target / "gwas_effects.csv"
        if not path.is_file():
            return StudyFacts(
                spec_dir=str(target),
                studies=[],
                with_ancestry=0,
                note=(
                    "No gwas_effects.csv in this module, so there is nothing to read. That is "
                    "not a defect: the file exists only after a GWAS pass has run. `population` "
                    "still wants the studied cohort's ancestry, from the paper itself."
                ),
            )

        # Keyed on the study rather than the association: `studies.csv` has one row
        # per (paper, variant) and the ancestry is a property of the study, so
        # collapsing here is what makes the answer usable at the grain it is wanted.
        seen: dict[tuple[str | None, str | None], dict] = {}
        not_found = 0
        with path.open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                # F207: a `not_found` row records that the Catalog has no association for
                # the variant. It names no study, so it is counted apart, never as one.
                if (row.get("status") or "").strip() == "not_found":
                    not_found += 1
                    continue
                key = (row.get("pmid") or None, row.get("study_accession") or None)
                entry = seen.setdefault(
                    key,
                    {
                        "pmid": key[0],
                        "study_accession": key[1],
                        "ancestry": row.get("ancestry") or None,
                        "trait": row.get("trait") or None,
                        "trait_efo_id": row.get("trait_efo_id") or None,
                        "rows": 0,
                    },
                )
                entry["rows"] += 1
                # First non-null wins per field rather than last: a later row that
                # happens to be blank must not erase an answer an earlier one gave.
                for field in ("ancestry", "trait", "trait_efo_id"):
                    if entry[field] is None and row.get(field):
                        entry[field] = row[field]

        studies = [
            StudyFact(**entry)
            # Deterministic, and never from dict iteration order.
            for _, entry in sorted(seen.items(), key=lambda kv: (kv[0][0] or "", kv[0][1] or ""))
        ]
        with_ancestry = sum(1 for s in studies if s.ancestry)

        # F207: say how far the join reaches, rather than tell the author to make it.
        cited: set[str] | None = None
        studies_csv = target / "studies.csv"
        if studies_csv.is_file():
            with studies_csv.open(encoding="utf-8", newline="") as handle:
                cited = {
                    pmid
                    for row in csv.DictReader(handle)
                    for pmid in extract_pmids(row.get("pmid") or "")
                }
        gwas_pmids = {pmid for s in studies for pmid in extract_pmids(s.pmid or "")}
        joined = None if cited is None else len(cited & gwas_pmids)

        parts = [
            f"{len(studies)} distinct studies in gwas_effects.csv, {with_ancestry} carrying an "
            "ancestry."
        ]
        if not_found:
            parts.append(
                f"{not_found} row(s) are the Catalog's `not_found` answers: no association for "
                "that variant, and no study."
            )
        if cited is None:
            parts.append("No studies.csv here, so no join was attempted.")
        else:
            parts.append(
                f"{joined} of the {len(cited)} PMIDs studies.csv cites are among these studies"
                + (
                    ": the GWAS studies are not the papers this module cites, so nothing here "
                    "answers its rows."
                    if joined == 0
                    else "; those rows can take the Catalog's cohort, the rest need the paper."
                )
            )
        parts.append(
            "For a joined row, `population` is free text for the cohort, and `ancestry` is "
            f"coded: {StudyRow.model_fields['ancestry'].description} The Catalog's strings are "
            "not those codes; translating them, and picking which of several cohorts applies, "
            "is yours."
        )
        return StudyFacts(
            spec_dir=str(target),
            studies=studies,
            with_ancestry=with_ancestry,
            not_found_rows=not_found,
            studies_csv_pmids=None if cited is None else len(cited),
            joined_pmids=joined,
            note=" ".join(parts),
        )

    # ----------------------------------------------------------------- #
    # Schema discovery
    # ----------------------------------------------------------------- #
    @mcp.tool(
        annotations=ToolAnnotations(
            title="List table kinds", read_only_hint=True, idempotent_hint=True
        )
    )
    def list_tables() -> TableList:
        """List the authorable table kinds and what each row is about.

        Start here when deciding which table a finding belongs in: the question is what
        the row's *subject* is, not what data you happen to have — a quantity with a
        threshold (repeat count, copy number, heteroplasmy fraction, activity score) is
        a binning table, not a variant row. `tables` is what you write; `sidecars` is
        what a pass writes for you, answered by `describe_machine_table`;
        `licensing.csv` sits under `tables` because it is the one fact sidecar a human
        authors; and `module_spec.yaml` is in neither, because it holds nested blocks
        rather than rows — `describe_spec_file` answers it.
        """
        tables = []
        for name in sorted(draft.DRAFTABLE):
            keyed_on, key_rule = _key_for(name)
            canonical = layout.preferred_spelling(name)
            tables.append(
                TableKind(
                    csv=name,
                    model=draft.DRAFTABLE[name].__name__,
                    subject=_subject_for(name),
                    keyed_on=keyed_on,
                    key_rule=key_rule,
                    companions=scaffold.companions_for([name]),
                    deprecated=layout.is_deprecated_spelling(name),
                    preferred=canonical if canonical != name else None,
                )
            )
        return TableList(
            tables=tables,
            sidecars=list(_PRODUCED_CSVS),
            note=_COMPOSITION_NOTE,
            produced_by=schema_versions(),
        )

    # Upstream glosses the somebody behind an attestation cell as a human, which is right for a
    # layer where nothing can record a reader. Here an agent reading a fetched article is a
    # reading that happened, so the rule is attribution rather than abstention — CLAUDE.md §2,
    # reversed 2026-08-20.

    @mcp.tool(
        annotations=ToolAnnotations(
            title="Describe a table kind", read_only_hint=True, idempotent_hint=True
        )
    )
    def describe_table(csv_name: str) -> TableDescription:
        """Describe one table kind: every column, its type, vocabulary and pick-list.

        Generated from the live pydantic models, so it cannot drift from what the
        compiler accepts. Ask before writing any vocabulary cell — several are not what
        intuition suggests, and `direction` is the one that catches everybody: it is an
        axis, never increase/decrease (that is `studies.csv`'s `effect_direction`), and
        the pick-list this tool returns is the whole of it. `redundancy_bearing` names
        the columns a later check compares against a source, so author those
        independently: filling one from the source that checks it makes the check
        vacuous. `attestation_bearing` is a subset
        and the stronger case — those cells assert that somebody read something, so
        quote what you located, verbatim, and record who located it, never the article's
        title (`fetch_fulltext`). Authored kinds only: a machine-produced sidecar goes
        to `describe_machine_table`, and `licensing.csv` is answered here.
        """
        _refuse_spec_file(csv_name)
        name = known_kind(csv_name, draft.DRAFTABLE, _PRODUCED_CSVS)
        described = hints.describe_table(name)
        # Both constants are global across kinds; narrow each to this table's
        # columns so an agent is not told to hand-author a column it has not got.
        present = {
            str(c["name"])
            for c in described.get("columns", [])
            if isinstance(c, dict) and c.get("name")
        }
        redundancy = _scoped_redundancy(name, present)
        # Copied rather than mutated: upstream's dict is its answer, and its column entry
        # carries the unscoped reason, which beside the scoped map is a second answer to one
        # question (F262).
        columns = [
            {**column, "redundancy_bearing": redundancy.get(str(column["name"]))}
            if "redundancy_bearing" in column
            else column
            for column in jsonable(described.get("columns", []))
        ]
        attestation = sorted(
            str(col)
            for col in getattr(hints, "ATTESTATION_BEARING", frozenset())
            if str(col) in present
        )
        return TableDescription(
            csv=described.get("csv", name),
            model=str(described.get("model", "")),
            columns=columns,
            requirements=jsonable(described.get("requirements", {})),
            key=jsonable(described.get("key", {})),
            redundancy_bearing=redundancy,
            attestation_bearing=attestation,
            produced_by=schema_versions(),
        )

    @mcp.tool(
        annotations=ToolAnnotations(
            title="Describe module_spec.yaml", read_only_hint=True, idempotent_hint=True
        )
    )
    def describe_spec_file() -> SpecFileDescription:
        """Describe `module_spec.yaml`: every top-level key and every block it carries.

        The one file a module always has, and the only one that is not a table — so
        `describe_table` cannot answer it and redirects here instead. Everything below is
        generated from the live model that validates the file, so the answer cannot drift
        from what the compiler accepts, and it arrives in ONE call: `weighting:` and its
        three fields, `authorship:` and what a contribution entry takes, `defaults:`,
        `module:` and which of its keys a registry stamps for you.

        Read `category`, and read it as YAML. A `defaulted` key here may be left out
        altogether and its default applies — a spec carrying nothing but `module:`
        validates — which is the opposite of the CSV rule about writing a default out
        rather than leaving a cell blank, because there are no cells in this file. On a
        block, `optional` plus required fields means write it completely or leave the key
        out: opening it commits you to what is under it.

        Two things this does not do. It writes nothing — `scaffold_module` creates the
        file, with a `<<REPLACE>>` in every cell you must settle. And it has no opinion on
        what belongs in a value: `weighting.scale` is free text on purpose, and what your
        weights mean is yours to state rather than ours to offer a pick-list for.
        """
        reference_doc = reference.authoring_reference()
        models = reference_doc["models"]
        root = ModuleSpecConfig.__name__
        blocks = _spec_blocks(ModuleSpecConfig, models)
        opens = {block.key: block.model for block in blocks}
        keys = []
        for field in jsonable(models[root]):
            # Copied rather than mutated: upstream's dict is its answer, and the pointer
            # into `blocks` is ours.
            entry = dict(field)
            entry["block"] = opens.get(str(entry.get("name")))
            keys.append(entry)
        return SpecFileDescription(
            file=_SPEC_FILE,
            model=root,
            keys=keys,
            blocks=blocks,
            registry_stamped=dict(reference_doc["registry_stamped_keys"]),
            note=(
                f"{_SPEC_FILE} is the module's identity and its authoring defaults, not data: "
                "no variant, no study and no threshold lives here. It is the only file a spec "
                "directory always has, and the compiler reads it before any table."
            ),
            produced_by=schema_versions(),
        )

    # Separate from `describe_table` structurally, not stylistically: that tool would
    # have had to answer `requirements`, `redundancy_bearing` and `attestation_bearing`
    # with empty values, and an empty `requirements` reads as *no requirements* rather
    # than *the question does not apply*. The `licensing.csv` carve-out is derived from
    # `draft.DRAFTABLE`, so a table upstream makes authorable moves on its own. Both are
    # pinned by `tests/test_authoring.py`, which is why neither is in the docstring: a
    # description is context every session pays for, and this is reasoning for whoever
    # edits the code.
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Describe a machine-produced table", read_only_hint=True, idempotent_hint=True
        )
    )
    def describe_machine_table(csv_name: str) -> MachineTableDescription:
        """Describe a sidecar a PASS wrote: every column, type and vocabulary. Read-only.

        `resolution.csv` plus the fact sidecars — ask `list_tables().sidecars` for the
        live roster rather than trusting a list in prose, this one included. Generated
        from the models, so "ask the tool, never memory" holds for the files an author
        *reads* as well as the ones they write. A produced table has no template, no
        linter and no requirements: nothing here writes or lints one, the answer says
        `hand_authored: false`, and the authoring routes redirect here rather than call
        the name unknown. `licensing.csv` is the exception and stays on `describe_table`
        — it is the one fact sidecar a human writes. A row here is not evidence of
        anything you authored; read `refusal` before editing one of these files by hand.
        """
        name = _machine_kind(csv_name)
        model = _PRODUCED_MODELS[name]
        # Upstream's own assembled column list, not a second assembly of ours. Its
        # per-table `describe_table` covers authored kinds only, but the whole-schema
        # `authoring_reference()` describes every model including these — and the two
        # are generated side by side, so taking this one keeps the column dicts the
        # same shape rather than re-deriving type/category/vocabulary here and drifting.
        payload = reference.authoring_reference()
        columns = jsonable(payload.get("models", {}).get(model.__name__, []))
        notes = payload.get("vocabulary_notes", {})
        for column in columns:
            # Per-member prose, merged the way `hints.describe_table` merges it for an
            # authored kind. No produced model carries a noted vocabulary today; the
            # merge is here so one added upstream reaches this surface too, which is the
            # drift upstream's own D1-4 was.
            if isinstance(column, dict) and column.get("vocabulary") in notes:
                column["notes"] = jsonable(notes[column["vocabulary"]])
        # The merge key, from the same accessor `describe_table` renders for an authored
        # kind — it answers for the machine-produced tables too since 0.6.5 (`S51`), which
        # is the half that matters here: these files are merge-not-clobber (the concordance
        # pair excepted, `REWRITTEN_WHOLE`), so the key is what decides whether a re-run
        # updates your row or appends beside it.
        key = hints.key_fields(name)
        return MachineTableDescription(
            csv=name,
            model=model.__name__,
            columns=columns,
            key=jsonable(asdict(key)) if key is not None else {},
            refusal=_machine_refusal(name),
            produced_by=schema_versions(),
        )

    @mcp.tool(
        annotations=ToolAnnotations(
            title="Table requirements", read_only_hint=True, idempotent_hint=True
        )
    )
    def table_requirements(csv_name: str) -> TableRequirements:
        """The three shapes of requiredness for a table kind — read all three.

        A list of required fields alone is not enough. `defaulted` columns are
        the trap: not required, and yet an empty cell arrives as None rather than
        as the field's default and fails on type. Write the default out
        explicitly. `any_of` carries the identity rules (rsid OR chrom+start)
        that no per-field flag can express.
        """
        _refuse_spec_file(csv_name)
        name = known_kind(csv_name, draft.DRAFTABLE, _PRODUCED_CSVS)
        req = draft.authoring_requirements(name)
        return TableRequirements(
            csv=req.get("csv", name),
            always=list(req.get("always", [])),
            any_of=[list(g) for g in req.get("any_of", [])],
            defaulted=jsonable(req.get("defaulted", {})),
            optional=list(req.get("optional", [])),
            produced_by=schema_versions(),
        )

    @mcp.tool(
        annotations=ToolAnnotations(
            title="Get a CSV template", read_only_hint=True, idempotent_hint=True
        )
    )
    def get_template(csv_name: str, stub: bool = False, rows: int = 1) -> TemplateResult:
        """Get a CSV template for a table kind: header only, or header plus stub rows.

        A stub row carries `<<REPLACE>>` in the cells a human must decide. That
        placeholder is rejected before type coercion by every loader — including
        enrich — so a half-filled table fails loudly on exactly the rows still to
        do, rather than compiling into a module that asserts nothing.
        """
        _refuse_spec_file(csv_name)
        name = known_kind(csv_name, draft.DRAFTABLE, _PRODUCED_CSVS)
        # Zero is header-only, and it is what a drafter wants to find: `draft.merge_rows`
        # keys new rows against the existing table and refuses one that does not validate,
        # and a scaffold stub is `<<REPLACE>>` in every required cell. Measured 2026-09-20
        # (F100): a three-kind PGx scaffold followed by `draft_from_cpic` failed on its own
        # stub, and a header-only file drafted cleanly. Upstream's `stub_template` already
        # took `rows=0`; only this guard stood between the two.
        if rows < 0:
            raise ToolError("rows must be >= 0 (0 writes the header only).")
        content = draft.stub_template(name, rows=rows) if stub else draft.blank_template(name)
        return TemplateResult(
            csv=name,
            content=content,
            stub=stub,
            note=(
                "Write CSVs with a CSV writer, never by splitting on commas — several "
                "conclusion values contain commas, and a column shift usually surfaces "
                "as a bizarre validation error three columns away."
                + (
                    " Every <<REPLACE>> must be replaced before any loader will read the file."
                    if stub
                    else ""
                )
            ),
            produced_by=schema_versions(),
        )

    # ----------------------------------------------------------------- #
    # Authoring
    # The 5-15 words is a norm rather than a validator: a length ceiling would refuse a merely
    # verbose spec, refuse it after the prose was written, and make six published modules
    # retroactively invalid. F58 / format-tree S63 — four of five reference specs end with the
    # byte-identical methodology sentence, so the field's one job was spent on the shared half.
    # ----------------------------------------------------------------- #
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Scaffold a spec directory",
            read_only_hint=False,
            idempotent_hint=True,
            destructive_hint=False,
        )
    )
    def scaffold_module(
        spec_dir: str,
        name: str | None = None,
        kinds: list[str] | None = None,
        rows: int = 1,
        dry_run: bool = False,
        species_taxon: int | None = None,
        genome_build: str | None = None,
    ) -> ScaffoldResult:
        """Create module_spec.yaml plus a stub CSV per table kind. Never overwrites.

        Re-runnable: run it again with a different `kinds` to add a table later, and
        anything already present is refused rather than clobbered — `dry_run=true` shows
        the plan first. `name` must be lowercase alphanumeric with underscores (`my-
        module` is rejected). Afterwards replace every `<<REPLACE>>` in
        module_spec.yaml; title, description and report_title are required and the
        placeholder blocks validation. Keep `description` to **one short sentence,
        roughly 5-15 words**: it becomes the catalog card's subtitle and is rendered
        whole. Say what this module distinguishes — methodology belongs in `weighting:`,
        `authorship:` and `README.md`. `rows=0` writes a header-only table: use it, or
        leave the kind out, for a table a `draft_from_*` tool will fill, because a
        drafter refuses a table whose stub row still carries `<<REPLACE>>`. A binning
        table (`repeat_alleles.csv`) keeps the one `unresolved=true` row every binning
        table must carry even at `rows=0`; drafters append past it. The spec states its
        species (`species_taxon`, an NCBI taxon id: 9615 is dog) and `genome_build`, spelled
        exactly as the format knows it: neither means human on GRCh38, a build alone gives
        its species, and a non-human species without a build is refused.
        """
        target = resolve_dir(spec_dir, settings, must_exist=False)
        for kind in kinds or []:
            _refuse_spec_file(kind)
        try:
            choice = species.resolve(species_taxon, genome_build)
        except species.SpeciesError as exc:
            raise ToolError(str(exc)) from exc
        requested = [known_kind(k, draft.DRAFTABLE, _PRODUCED_CSVS) for k in (kinds or [])]
        # Zero is header-only, and it is what a drafter wants to find: `draft.merge_rows`
        # keys new rows against the existing table and refuses one that does not validate,
        # and a scaffold stub is `<<REPLACE>>` in every required cell. Measured 2026-09-20
        # (F100): a three-kind PGx scaffold followed by `draft_from_cpic` failed on its own
        # stub, and a header-only file drafted cleanly. Upstream's `stub_template` already
        # took `rows=0`; only this guard stood between the two.
        if rows < 0:
            raise ToolError("rows must be >= 0 (0 writes the header only).")

        # Write to the file you read. Upstream's scaffold creates whatever spelling it
        # is handed, so asking for `sources.csv` on a fresh module would create the
        # deprecated one — a file that stops being read at format 1.0, in a module
        # being written today. `sidecar_write_path` answers with the copy that already
        # exists and the preferred spelling otherwise, which is the same rule the
        # enricher's passes follow, so the two cannot produce a second copy between them.
        renamed: list[str] = []
        resolved: list[str] = []
        for kind in requested:
            if layout.preferred_spelling(kind) == kind:
                resolved.append(kind)
                continue
            actual = layout.sidecar_write_path(target, kind).name
            if actual != kind:
                renamed.append(f"{kind} -> {actual}")
            resolved.append(actual)
        requested = resolved

        plan = scaffold.scaffold_module(
            target, kinds=requested, name=name, rows=rows, dry_run=dry_run
        )
        created = [str(p) for p in plan.created]
        refused = [f"{p}: {why}" for p, why in plan.refused]
        # 0.14 reads a module's species and build from the spec, and a 0.13 reader refuses the
        # warning a 0.14 compile gives a spec stating neither, so a new spec states both
        # (RM185). Only a spec this call created is stamped: one already there is the author's.
        spec_file = target / "module_spec.yaml"
        if plan.written and any(Path(p) == spec_file for p in plan.created):
            spec_file.write_text(
                species.stamp(spec_file.read_text(encoding="utf-8"), choice), encoding="utf-8"
            )

        # `companions_for` applies the conditional half of the mapping upstream 0.6.5
        # made public (our `S49`, their RM114): `studies.csv` pulls `variants.csv` in
        # only when nothing else recognised was asked for, so scaffolding a binning
        # module beside its evidence no longer invites an empty `variants.csv` that
        # would compile strict-green while asserting nothing. `scaffold_module` uses the
        # same function, so this warning cannot contradict what the run did.
        missing_companion = [
            f"{c} is needed beside {', '.join(requested)}"
            for c in scaffold.companions_for(requested)
            if not (target / c).exists()
        ]
        spelling_notes = [
            f"created {swap} instead: that is the current spelling, and the one you asked for "
            f"is read but deprecated, and removed at format 1.0"
            for swap in renamed
        ]
        return ScaffoldResult(
            spec_dir=str(target),
            created=created,
            refused=refused,
            warnings=list(plan.warnings) + missing_companion + spelling_notes,
            written=plan.written,
            species_taxon=choice.species,
            genome_build=choice.genome_build,
            next_step=(
                "Replace every <<REPLACE>> in module_spec.yaml (title, description, "
                "report_title are required; keep description to one short sentence, "
                "roughly 5-15 words - it is the catalog card's subtitle, rendered "
                "whole, and methodology belongs in weighting:, authorship: and "
                "README.md instead), then author the CSV rows and lint them "
                "with lint_rows before validating. A table a draft_from_* tool will "
                "fill must not keep its stub row: the drafter refuses a row carrying "
                "<<REPLACE>>, so delete the row (keep the header) or scaffold that "
                "kind with rows=0."
            ),
        )

    # `alterations` here carries normalizations that were APPLIED and is usually empty on a
    # valid table; upstream's `inspect_rows` reports the left-to-you columns as findings
    # instead. The refusals with `applied=false` come from `lookup_variant` and
    # `lookup_citation`, the tools actually holding a value they could have written. Roughly six
    # in ten conclusion warnings are real, the rest comparative or quoted prose, which is why it
    # is not an error.

    @mcp.tool(
        annotations=ToolAnnotations(
            title="Lint CSV rows", read_only_hint=True, idempotent_hint=True
        )
    )
    def lint_rows(csv_name: str, csv_text: str) -> LintResult:
        """Lint CSV text against a table kind. Writes nothing, anywhere.

        Pass the rows as text, so use it *before* writing anything to disk, and read all
        three levels: `error` blocks a compile, `warning` does not (a `risk` state with
        a positive weight compiles happily), and `info` names the columns deliberately
        left to you — the redundancy-bearing ones, yours to author independently because
        filling one from the source that later checks it makes that check vacuous.
        **Read `source` on each finding**: `upstream` is the compiler's own, carried
        across field-for-field, while `just-module-creator` is one this layer computed
        and never blocks a compile whatever its level — on `variants.csv` those are two
        rules over `conclusion` (a warning where the prose names a genotype that is not
        the row's own, an info where genotypes that score differently share one
        sentence), and on `studies.csv` the repeated-quote shape.
        """
        _refuse_spec_file(csv_name)
        name = known_kind(csv_name, draft.DRAFTABLE, _PRODUCED_CSVS)
        report = hints.inspect_rows(name, csv_text)
        findings = to_findings(report.findings)
        # Ours, not upstream's, and each says so in `source`. Appended rather than
        # merged into upstream's order so the transported half stays untouched.
        findings += authored_checks.findings_for_csv_text(name, csv_text)
        return LintResult(
            csv=report.csv_name,
            rows_in=report.rows_in,
            errors=sum(1 for f in findings if f.level == "error"),
            warnings=sum(1 for f in findings if f.level == "warning"),
            findings=findings,
            alterations=to_alterations(report.alterations),
            normalized_csv=_echo_if_it_differs(csv_text, report.csv_out),
        )

    # ----------------------------------------------------------------- #
    # Validate / compile
    # ----------------------------------------------------------------- #
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Validate a spec", read_only_hint=True, idempotent_hint=True
        )
    )
    async def validate_module(spec_dir: str, strict: bool = True) -> ValidationReport:
        """Pre-flight a spec directory. Writes nothing.

        Pass the SAME `strict` you intend to compile with — several checks are a ladder,
        a warning under best-effort and an error under strict, so a modeless pre-flight
        answers for the other compile; the default is strict because that is what the
        registry runs. `strict` means *reproducible*, not *correct*: it refuses when
        resolution left something it could not reproduce and has no opinion on whether
        your coordinates name the variant you meant, so read `warnings` even on a pass.
        A green answer says the module builds and nothing more — `audit_module` asks
        what somebody still has to decide, over the same files and without a network.
        """
        target = resolve_dir(spec_dir, settings)
        result = await run_sync(lambda: compiler.validate_spec(target, strict=strict))
        # Same reading as compile_module's: an empty summary beside warnings is "not
        # classified", so `carried` is null there rather than an empty list.
        summary = dict(getattr(result, "warnings_summary", None) or {})
        classified = bool(summary) or not result.warnings
        return ValidationReport(
            valid=result.valid,
            strict=strict,
            errors=list(result.errors),
            # RM378: each error's code is lost once it crosses as a plain string; the summary
            # is upstream's own count of them, keyed on the code.
            errors_summary=dict(result.errors_summary),
            warnings=list(result.warnings),
            warnings_summary=summary,
            carried=list(getattr(result, "carried", None) or []) if classified else None,
            info=list(result.info),
            authored_findings=await run_sync(lambda: authored_checks.findings_for_spec_dir(target)),
            stats=jsonable(result.stats),
        )

    # RM31 part 3. The ledger has one writer, the host hook, which records this call from its
    # arguments; the tool validates and says so, and writes nothing itself. The alternative, a
    # second writer here, could not anchor the passage: the fetched texts live in the hook's
    # session buffer, which this server cannot name. The cost: with the hook off, nothing is
    # kept, and the result says that rather than claiming a record.
    #
    # RM32 slice 3, decision 4 ("nothing about the author is written that they have not seen"):
    # an `author` decision is shown to the person through MCP elicitation before it counts, so
    # the approval is a step inside the tool, not a reminder. Declined, or failed mid-question,
    # the result says `approved: false` and the hook records nothing. A host that cannot elicit,
    # or a question dismissed or auto-cancelled (`claude -p`, F166), leaves `approved: null`:
    # the agent may have asked in the chat, which no tool sees, so it is kept as stated and
    # labelled unseen, never refused (refusing would push the record into prose).
    # Reversal: drop the elicit block and the `approved` field; the hook then records every
    # author decision from its arguments, as 0.48.14 did.
    #
    # F310: the question has no bound, and none is the server's to set. On the 2026-07-28 wire the
    # tool returns at once and the HOST holds the question; an open Claude Code session held it
    # 35 min until someone pressed Esc, logged as one call (measured by the liaison under headless
    # Claude Code, 2026-12-22: `on_modern_wire` read true). Rejected: a fallback in the wire test
    # (measured wrong) and a server-side timeout (no server wait exists on that path; on the
    # handshake arm it would drop an answer a person gave late). What is ours: the description says
    # the call holds until a person answers, and `waited_s` says how long the question stood, so a
    # one-millisecond cancel (`claude -p`, F166) and a 35-min one read apart. The modern arm times
    # it through `request_state`, which the host echoes; a host that does not leaves it null.
    # Not asking at all when nobody is there changes decision 4 and is the person's to decide.
    @mcp.tool(
        annotations=ToolAnnotations(title="State a decision for the ledger", read_only_hint=True)
    )
    async def record_decision(
        spec_dir: str,
        subject: str,
        verdict: str,
        why: str,
        basis: str,
        passage: str | None = None,
        by: str = "agent",
        ctx: Context | None = None,
    ) -> DecisionStated | InputRequiredResult:
        """Hand the provenance ledger a decision no edit shows: a paper read and set aside, a
        variant left out, how a weight was set. The host hook records it at the module's next
        table edit; this tool writes nothing.

        `basis` is `read` (give `passage`, verbatim from an article fetched this session),
        `recalled` (from knowledge, not read here) or `author` (the person decided; `why` is
        an English paraphrase of it). An `author` decision is shown to the person to approve
        first: declined, nothing is recorded (`approved: false`); dismissed, or a host that
        cannot ask, leaves `approved: null`, kept as stated. The question holds the call until a
        person answers at the host, and nothing in this server times it out: with nobody at the
        session, do not state an `author` decision. `trace_module` reads it back as
        `anchored` (the passage is in a fetched text and names the variants the decision
        names), else `declared` or `recalled`. Anchored is never a verdict that the passage
        supports it.
        """
        target = resolve_dir(spec_dir, settings)
        if not (target / "module_spec.yaml").is_file():
            raise ToolError(f"{spec_dir} holds no module_spec.yaml, so no module to record for.")
        if basis not in {"read", "recalled", "author"}:
            raise ToolError("`basis` is `read`, `recalled` or `author`.")
        if by.strip().lower() == "author" and basis != "author":
            # The person's decision goes through their approval; `by` alone would skip it.
            raise ToolError("A decision by the author takes `basis='author'`, which asks them.")
        if not subject.strip() or not verdict.strip() or not why.strip():
            raise ToolError("`subject`, `verdict` and `why` each need words.")
        off = os.environ.get("JMC_TRACE", "").strip().lower() in {"0", "false", "no", "off"}
        note = (
            "JMC_TRACE=0 here, so the hook records nothing and this decision is not kept."
            if off
            else (
                "Recorded at the module's next table edit. A `read` reason reads `anchored` "
                "only if its passage is verbatim in an article fetched this session and names "
                "the variants the decision names; whether it supports the reason stays a reading."
                if basis == "read"
                else "Kept as a stated reason and labelled so; it never counts as evidence."
            )
        )
        approved: bool | None = None
        can_ask = ctx is not None and ctx.session.check_client_capability(
            ClientCapabilities(elicitation=ElicitationCapability())
        )
        # The answer, from either wire: `accept` / `decline` / `cancel` and whether it said yes,
        # or the reason the question failed. Declared support, so a failure came after the
        # person may have seen it, or mid-question: not an approval, and nothing is recorded
        # (never `null`, which reads as "this host cannot ask").
        action: str | None = None
        said_yes = False
        failed: str | None = None
        waited_s: float | None = None
        if basis == "author" and ctx is not None and can_ask:
            question = f"Record this as your decision about {subject} ({verdict})?\n\n{why}"
            if on_modern_wire(ctx):
                # F172. The 2026-07-28 wire has no back-channel for a server's question
                # (`ctx.elicit` raises there), so the tool asks the wire's own way: it returns
                # an input-required result, the host puts the question to the person and calls
                # again carrying the answer. Safe to run twice: this tool writes nothing.
                responses = ctx.input_responses or {}
                reply = responses.get(_APPROVAL)
                if reply is None:
                    return InputRequiredResult(
                        input_requests={
                            _APPROVAL: ElicitRequest(
                                params=ElicitRequestFormParams(
                                    message=question, requested_schema=_YES_NO
                                )
                            )
                        },
                        request_state=datetime.now(UTC).isoformat(),
                    )
                waited_s = _seconds_since(ctx.request_state)
                if isinstance(reply, ElicitResult):
                    action = reply.action
                    said_yes = action == "accept" and (reply.content or {}).get("value") is True
                else:
                    failed = f"the host answered with a {type(reply).__name__}, not the question's"
            else:
                put = datetime.now(UTC)
                try:
                    answer = await ctx.elicit(
                        question, response_type=bool, response_title=_APPROVE_TITLE
                    )
                except MCPError as exc:
                    failed = exc.error.message
                else:
                    waited_s = round((datetime.now(UTC) - put).total_seconds(), 3)
                    if isinstance(answer, CancelledElicitation):
                        action = "cancel"
                    elif isinstance(answer, AcceptedElicitation):
                        action, said_yes = "accept", answer.data is True
                    else:
                        action = "decline"
        if basis == "author" and ctx is not None and not can_ask:
            note += (
                " This host cannot show the wording to the person from inside a tool, so it is "
                "kept as stated, `approved: null`: record only wording they approved in the chat."
            )
        elif failed is not None:
            approved = False
            note = (
                f"The question to the person failed ({failed}), so nothing is recorded. Ask them "
                "in the chat, then call again."
            )
        elif action == "cancel":
            # F166: `claude -p` answers `cancel` in about a millisecond, with nobody there, and a
            # person closing the dialog answers the same. Neither is a refusal: kept as stated
            # and unseen, like a host that cannot ask. Only `decline` is a no. An open session
            # with nobody at it answers nothing until someone closes it (F310): `waited_s` tells
            # the two apart. The sentence names both causes and says the wait, never picking one:
            # a boundary between "at once" and "a person" would be a guess (F314).
            after = f" after {waited_s:g} s" if waited_s is not None else ""
            note += (
                f" The question was dismissed{after}: a person closing it and a host with nobody "
                "there both answer so. It is kept as stated, `approved: null`: record only "
                "wording they approved in the chat."
            )
        elif action is not None:
            # A yes/no answer: accepting the form with a no is a decline too.
            approved = said_yes
            if not approved:
                note = (
                    "The person declined this wording, so nothing is recorded. Ask how they "
                    "would put it, then call again with their wording."
                )
        return DecisionStated(
            spec_dir=str(target),
            subject=subject,
            verdict=verdict,
            basis=basis,
            recording="off" if off else "hook",
            approved=approved,
            waited_s=waited_s,
            note=note,
        )

    # RM31 part 2, the join over the ledger `tracehook` writes. Offline and read-only like the audit
    # beside it. The quote-bearing table is upstream's (`hints.REDUNDANCY_BEARING_TABLES`) and the
    # authored tables are the compiler's (`spec_tables`), so no table is named here. Its scope is
    # stated in the result because "traced" invites reading more than it says: the tester's read of
    # the hand trial found a traced quote beside a weight nothing recorded (DESIGN §10).
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Trace a module's rows to its ledger", read_only_hint=True, idempotent_hint=True
        )
    )
    async def trace_module(spec_dir: str) -> TraceReport:
        """Join every authored row back to the module's provenance ledger. Offline; writes nothing.

        The ledger is `logs/trace/*.jsonl`, which this plugin's host hook writes while a module is
        authored. Each row comes back `written: recorded | not_recorded | unknown`, and each row of
        the quote-bearing table also gets a citation state: `traced` (the cited article came back
        from a recorded search or citation list, was fetched, and the quote sits verbatim in it),
        `contradicted` (the quote is the article's title or a piece of it, or is not in the text
        fetched for its citation) or `not_traceable`, with the reason: a citation no recorded
        search returned is an unknown route, never evidence against the row.

        Each `record_decision` comes back `anchored` (its passage is in a fetched text and names
        the decision's variants, with where to read it), `declared` or `recalled`. Anchored is
        never support: read the passage beside the reason. Questions the person answered are
        counted (their words are never kept) beside the decisions recorded as theirs, so an
        answer nothing recorded shows up. Nothing here says a row is right or
        reads a basis for a judged cell (weight, direction, conclusion), and a row written before
        the ledger existed is `not_traceable`, an unknown, not a failure.
        """
        target = resolve_dir(spec_dir, settings)
        # A table that does not validate raises here today, and from 0.16 (RM748) so does a
        # module_spec.yaml that is missing or does not load.
        try:
            tables, _build = await run_sync(lambda: compiler.spec_tables(target))
        except ValueError as exc:
            raise ToolError(
                f"{target.name} cannot be traced: its spec does not load ({exc}). Fix it "
                "(validate_module names each problem) and ask again."
            ) from exc
        quote_tables = hints.REDUNDANCY_BEARING_TABLES.get(trace.QUOTE_COLUMN, frozenset())
        ledger = await run_sync(lambda: trace.read_ledger(target))
        states = await run_sync(
            lambda: trace.trace_with(target, sorted(tables), quote_tables, ledger)
        )
        counts = Counter(f"written:{s.written}" for s in states)
        counts.update(f"citation:{s.citation}" for s in states if s.citation is not None)
        contradicted = counts.get(f"citation:{trace.CONTRADICTED}", 0)
        decided = trace.decision_states(ledger)
        to_read = sum(1 for d in decided if d.witness == "anchored")
        if not ledger.files:
            next_step = (
                "This module has no ledger, so every row reads not_traceable. Its rows came before "
                "the ledger, with JMC_TRACE=0, on a host whose hooks were not approved, or by a "
                "route the hook did not see in a module no tool of ours was asked about. Which "
                "one is not recorded. It is an unknown, not a defect."
            )
        elif contradicted:
            next_step = (
                f"{contradicted} row(s) have evidence against their citation. Read each `why`: "
                "re-read the paper and fix the row, or cite the paper that does support it."
            )
        else:
            next_step = (
                "Nothing contradicts a citation. Rows not_traceable have no recorded chain: a "
                "reviewer's attention belongs there first. Judged cells are not covered here."
            )
        if decided:
            next_step += (
                f" {len(decided)} stated decision(s), {to_read} anchored: read each anchored "
                "passage at `passages` beside its reason, since anchored is not support."
            )
        authored = sum(1 for d in ledger.decisions if d.get("basis") == "author")
        asked = ledger.questions_answered + ledger.questions_unread
        if asked:
            # RM32: an answer is the person's decision only if it settled something about the
            # module, which the count cannot tell; so this points at the gap, never at a row.
            unread = (
                f", and {ledger.questions_unread} more whose answers could not be read"
                if ledger.questions_unread
                else ""
            )
            next_step += (
                f" The person answered {ledger.questions_answered} question(s) in recorded "
                f"sessions{unread} (the words are not kept), and {authored} decision(s) are "
                "recorded as theirs: where an answer settled something about this module and no "
                "decision says so, record it with record_decision(basis='author')."
            )
        return TraceReport(
            spec_dir=str(target),
            ledgers=ledger.files,
            events=dict(ledger.counts),
            unreadable_lines=ledger.unreadable_lines,
            rows=[TracedRow(**vars(s)) for s in states],
            decisions=[TracedDecision(**vars(d)) for d in decided],
            counts=dict(sorted(counts.items())),
            questions_answered=ledger.questions_answered,
            questions_unread=ledger.questions_unread,
            author_decisions=authored,
            scope=(
                "Whether a recorded edit wrote each row, and whether each citation in the "
                "quote-bearing table holds together against the recorded searches and fetches. "
                "Not whether any row is right, nor the basis of weight, direction or conclusion."
            ),
            next_step=next_step,
        )

    @mcp.tool(
        annotations=ToolAnnotations(
            title="Audit a module offline", read_only_hint=True, idempotent_hint=True
        )
    )
    async def audit_module(
        spec_dir: str, fill: bool = True, enriched_with: str | None = None
    ) -> AuditReport:
        """Ask what a curation pass would ask. Offline, reads only; writes nothing.

        **Every other gate here answers "will this build?".** `validate_module`,
        `compile_module`, `lint_rows`, `registry_check` and `registry_validate` all
        answer that question in different words, and they are right to pass a module
        that builds. Two unattended curation passes over eighteen real modules found
        every genuine defect by writing arithmetic over the CSVs instead, while every
        one of those tools returned green.

        The output is a **decision list**, not a findings dump. `decisions` is what
        somebody has to choose about; `clear` is what computed and found nothing;
        `not_computed` is what could not be computed and why, which is **not** a pass
        — the file it reads is missing, so nothing about that signal is established.

        What it asks, each answer carrying its name: `weight_scale` (does `weighting:`
        say what `weight` means, both ways), `checks_that_never_ran` (a recorded
        check over zero subjects or skipped), `findings_without_detail` (a count of
        disagreements with none kept), `effect_size_is_its_own_z` (an `effect_size`
        that is the Z of its own p-value), `clinical_claims_without_studies` and
        `directional_claims_without_studies` (a claim with no paper behind it),
        `sidecar_rows_nothing_authors` (a derived row for a variant no table names),
        `haplotype_sites_without_ref` (a haplotype site with no reference base, and
        the haplotypes and pairs it leaves unplaceable), `indels_not_left_aligned` (an
        indel the enricher found spelled right of its leftmost position, which a
        position join misses) and `derivations_changed_since`
        (derived tables a later enricher derives differently; needs `enriched_with`,
        the release last enriched with, e.g. `0.9.0`). `fill` adds a per-column fill
        count for every authored table: data rather than a decision.

        **It reports and never repairs, and a signal is not a verdict on the work.**
        A module that raises one is out of date or undeclared, not broken; several of
        these have honest explanations and a run producing this shape retracted two
        of its own three findings. Nothing here moves whether the module compiles,
        and a clean audit is not evidence the module is right — it is evidence that
        the questions named above, computable without a network, came back quiet.
        """
        target = resolve_dir(spec_dir, settings)
        if enriched_with is not None:
            # Upstream raises ValueError on a malformed stamp or a span running backwards.
            try:
                rederive_reasons(enriched_with, version("just-dna-enricher"))
            except ValueError as exc:
                raise ToolError(f"enriched_with: {exc}") from exc

        def read() -> AuditReport:
            decisions, clear, blocked = audit.run(target, enriched_with)
            return AuditReport(
                spec_dir=str(target),
                decisions=decisions,
                clear=clear,
                not_computed=blocked,
                fill=audit.column_fill(target) if fill else [],
                note=(
                    "Offline, over the authored files only. A quiet audit means these signals "
                    "found nothing, never that the module is correct — nothing here reads a "
                    "source, and anything that would is a check rather than an audit."
                ),
            )

        return await run_sync(read)

    # Re-drafting moves the digest too: the licence table re-stamps `fetched_at`, which is
    # inside it. A `risk` state with a positive weight is the other warning that compiles clean.

    @mcp.tool(
        annotations=ToolAnnotations(
            title="Compile a module",
            read_only_hint=False,
            idempotent_hint=True,
            destructive_hint=False,
        )
    )
    # Why the warning channel is three fields rather than one list (upstream RM131):
    # `warnings` keeps its exact text so nothing that greps a phrase breaks, and the two
    # beside it are what a consumer had been re-deriving from that prose. A code names
    # the FINDING, never the emission site, so a refactor upstream cannot rename a
    # published key and one code carries one remediation. The vocabulary is a one-way
    # door and closed: a consumer pinned to an older `just-dna-format` refuses a manifest
    # carrying a code minted after their pin, because `warnings_summary`'s validator
    # checks its keys — which is why the schema package is upgraded alongside the
    # compilers whose manifests it reads, and is the same shape as the contract mismatch
    # `registry_health` reports.
    async def compile_module(
        spec_dir: str,
        output_dir: str,
        strict: bool = True,
        ctx: Context | None = None,
    ) -> CompileReport:
        """Compile a spec directory into a parquet artifact plus manifest.json.

        Offline and deterministic: it consumes the `resolution.csv` that enrich produced
        and never fetches one. Recompiling an untouched spec reproduces every hash
        **under one compiler version** — upgrading the compiler moves `artifact_digest`
        on purpose and moves `content_signature` on nothing, so compare the second
        across versions. A green compile is not evidence the module is correct: read
        `warnings`, since a genotype whose alleles are not at its locus compiles cleanly
        under best-effort. Read `resolution_subjects` beside `fully_resolved` — over an
        empty list that flag is vacuously true, and all five counters are null on a
        pre-0.6 artifact, where **null never means zero**. `warnings_summary` counts
        those warnings by kind and `carried` names the ones no edit can clear, so
        `actionable` is what the author still owes — switch on a code rather than a
        phrase, and read `carried: null` as *unclassified*, never as *none*.
        """
        source = resolve_dir(spec_dir, settings)
        out = resolve_dir(output_dir, settings, must_exist=False)
        # Warned, not refused, and the difference is deliberate. `<spec>/build` is the
        # obvious place to put it and real modules here do exactly that, so refusing
        # would condemn working layouts. What it costs shows up two steps later and
        # nowhere near the cause: the compile copies `README.md` into `output_dir`, the
        # registry uploader walks the spec tree recursively, and `registry_check` then
        # answers `ambiguous_spec_layout — README.md arrives from more than one path`
        # with a 422. A benchmark run lost a confusing detour and a full restructure to
        # it, with nothing pointing back at this call (`F76`).
        layout_note: list[str] = []
        if out == source or source in out.parents:
            layout_note.append(
                f"{out.name!r} is inside the spec directory. The compile copies "
                "README.md into it, and a later registry call walks the spec tree and "
                "refuses two of them: 'ambiguous_spec_layout — README.md arrives from "
                "more than one path'. Nothing is wrong with the artifact; move the "
                "output beside the spec rather than under it before publishing."
            )
        if ctx:
            await narrate(ctx, f"Compiling {source.name} -> {out}")

        result = await run_sync(lambda: compile_pinned(source, out, strict=strict))

        manifest = result.manifest
        comp = getattr(manifest, "compilation", None) if manifest else None
        artifact = getattr(manifest, "artifact", None) if manifest else None

        # The coded-warning channel (upstream RM131), read off the manifest rather than
        # re-derived. It has to be, twice over: a `CodedWarning` is a `str` subclass that
        # loses its code at any pydantic field, so the codes cannot survive this model's
        # own `warnings` list; and `findings.classify` withholds rather than
        # part-classifying, so calling it on a list we have already prepended to would
        # answer about the wrong list.
        #
        # **An empty summary is two answers and only one of them is "nothing".** A
        # compiler that did not classify emits none, and so does a compile with no
        # warnings. Telling them apart is what keeps `carried: null` from being read as
        # "nothing is carried" — the same null-is-not-zero rule the five resolution
        # counters below carry, at a different grain.
        summary = dict(getattr(comp, "warnings_summary", None) or {})
        upstream_warnings = list(result.warnings)
        classified = bool(summary) or not upstream_warnings
        carried = list(getattr(comp, "carried", None) or []) if classified else None
        all_warnings = layout_note + upstream_warnings
        actionable = (
            [w for w in all_warnings if w not in set(carried)] if carried is not None else None
        )

        return CompileReport(
            success=result.success,
            output_dir=str(result.output_dir) if result.output_dir else None,
            errors=list(result.errors),
            errors_summary=dict(result.errors_summary),
            # Ours first: it is about this call's arguments and is actionable now,
            # where the compiler's are about the module. Never merged into the
            # compiler's list — a warning of ours must be legible as ours.
            warnings=all_warnings,
            warnings_summary=summary,
            carried=carried,
            actionable=actionable,
            next_step=_unplaced_next_step(list(result.errors)),
            stats=jsonable(result.stats),
            artifact_digest=getattr(artifact, "digest", None),
            content_signature=getattr(manifest, "content_signature", None),
            toolchain=getattr(comp, "toolchain", None),
            built_with=built_with(),
            resolution_signature=getattr(comp, "resolution_signature", None),
            fully_resolved=getattr(comp, "fully_resolved", None),
            # RM44/S31/S33. `getattr(..., None)` is the honest default rather than a
            # convenience: on a pre-0.6 manifest these are genuinely absent, and each
            # has a meaningful zero, so coalescing to 0 would report a module with no
            # positional rows where nothing had counted them.
            resolution_subjects=getattr(comp, "resolution_subjects", None),
            positional_rows=getattr(comp, "positional_rows", None),
            positional_rows_placed=getattr(comp, "positional_rows_placed", None),
            expanded_keys=getattr(comp, "expanded_keys", None),
            expanded_rows=getattr(comp, "expanded_rows", None),
            files=[f.name for f in getattr(artifact, "files", []) or []],
            # 0.12 RM507: the misses a reverse restores, so an artifact compiled offline says
            # which rsIDs the snapshot and the dbSNP history lane answered as absent.
            resolution_misses=getattr(comp, "resolution_misses", None),
            # 0.12 RM542 C1: the manifest's `scoring` block, upstream's model dumped as it is.
            # Null on a module with no prediction model, and on a failed compile.
            scoring=jsonable(scoring.model_dump(mode="json"))
            if (scoring := getattr(manifest, "scoring", None)) is not None
            else None,
        )

    @mcp.tool(
        annotations=ToolAnnotations(
            title="Close a module", read_only_hint=False, idempotent_hint=True
        )
    )
    async def close_module(
        spec_dir: str,
        closed_by: str | None = None,
    ) -> ClosureResult:
        """Declare this module's authoring phase finished, bound to its authored bytes.

        Authoring had no end, so every check that needed to know whether a stub
        was still a stub was guessing. This is the end. It writes a `closure`
        into the module's `verification.json` naming the hash of
        `module_spec.yaml` and the authored CSVs **as they stand right now**.
        Edit any of them afterwards and the hash moves, the compiler drops the
        closure, and the module is open again — which is the point, not a bug.

        **Nothing does this for you and nothing should.** `validate_module` stays
        read-only however cleanly it passes: a record stamped by whatever
        happened to run says only that something ran. Run this when the module is
        done, not to clear the warning a compile prints — an unclosed module is a
        true statement about a module still being written.

        It does **not** refuse on warnings. An unresolved rsID or an ungrounded
        threshold is a legitimate thing to call finished; only a spec that will
        not validate is refused.

        `closed_by` is legibility, never proof — it is a string nobody checks.
        Signing a closure needs a private key, which this server deliberately
        does not take: a key that reaches a tool argument has been logged.
        Use `just-dna-compiler close <spec-dir> --private-key …` for that.
        """
        target = resolve_dir(spec_dir, settings)
        result = await run_sync(lambda: compiler.close_module(target, closed_by=closed_by or None))
        return ClosureResult(
            closed=result.closed,
            spec_dir=str(target),
            path=str(result.path) if result.path else None,
            module_hash=result.module_hash,
            signed=result.signed,
            dropped_checks=list(result.dropped_checks),
            errors=list(result.errors),
            errors_summary=dict(result.errors_summary),
            warnings=list(result.warnings),
        )

    # ----------------------------------------------------------------- #
    # Full schema dump
    # ----------------------------------------------------------------- #
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Authoring reference", read_only_hint=True, idempotent_hint=True
        ),
    )
    def authoring_reference(schemas: bool = False) -> str:
        """The complete generated description of the authoring DSL, as JSON.

        Every model, column, vocabulary and one-of rule at once, generated from
        the live pydantic models. Large — prefer `describe_table` for one table.
        Pass `schemas=true` for raw JSON Schema instead of the summary form.
        """
        payload = reference.json_schemas() if schemas else reference.authoring_reference()
        # A dict rather than a model here, because ~30 dossiers document the access
        # path `authoring_reference()["models"][...]` and a wrapper would break every
        # one. Shallow-copied rather than mutated: the payload is upstream's to own.
        # `produced_by` cannot collide in either form — the summary form's keys are
        # fixed and the `schemas=True` form's are CamelCase model names.
        stamped = {**payload, "produced_by": schema_versions().model_dump()}
        return json.dumps(stamped, indent=2, default=str)

    # ----------------------------------------------------------------- #
    # Integrity — did the content change, and is the artifact intact
    # ----------------------------------------------------------------- #
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Content signature", read_only_hint=True, idempotent_hint=True
        ),
    )
    async def module_signature(spec_dir: str) -> SignatureResult:
        """The content signature of the authored data tables. No compile, no network.

        Use it to tell whether two specs carry the same rows, and to check a
        `reverse` round-trip. It hashes the tables in `covers` (and the declared
        build), folding module_spec.yaml's `defaults:` into each row first, so a
        value written once under `defaults:` and on every row are one content.
        Files in `outside` (the licence table, the rest of module_spec.yaml such
        as title and weighting) can differ under one signature; `compare_modules`
        reads them.
        """
        target = resolve_dir(spec_dir, settings)
        # 0.15 (RM693, B1-b): upstream raises `SpecError` (a ValueError) on a spec `load_spec`
        # refuses, where 0.14 hashed it under GRCh38; the diagnosis is the answer, not a crash.
        try:
            sig = await run_sync(lambda: compiler.content_signature(target))
        except ValueError as exc:
            raise ToolError(
                f"{target.name} has no content signature: its module_spec.yaml does not load "
                f"({exc}). Fix the spec (validate_module names each problem) and ask again."
            ) from exc
        # F246: the scope is read off upstream, never listed here: `spec_tables` is the
        # mapping `content_signature` hashes, and whatever else a spec may hold is outside.
        tables, _build = await run_sync(lambda: compiler.spec_tables(target))
        covers = sorted(tables)
        outside = sorted(
            name
            for name in RECOGNIZED_SPEC_FILES
            if name not in tables and (target / name).is_file()
        )
        return SignatureResult(
            spec_dir=str(target),
            content_signature=sig,
            covers=covers,
            outside=outside,
            note=(
                f"Covers the rows of {', '.join(covers) or 'no table'} and the declared build, "
                "not every authored file: those in `outside` can change and leave it unmoved "
                "(module_spec.yaml counts only through its build and `defaults:`). Not the "
                "compiled artifact either: artifact.digest moves whenever licensing.csv "
                "re-stamps fetched_at, and on a compiler upgrade, so a digest change is not "
                "evidence that content changed. This signature holds across both."
            ),
        )

    # F244: upstream's `verify_manifest` re-hashes only `artifact.files[]` unless told to;
    # inputs, readme, derived sidecars, logs, logo and provenance each have a switch, all off
    # by default, so a rewritten variants.csv or README verified. Every switch is on here.
    # Inputs are checked only when some are on disk: a local compile's output holds none
    # (they stay in the spec directory), and upstream raises on a missing one. F245: the
    # signature counts as checked only when one was compared against the key.
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Verify an artifact", read_only_hint=True, idempotent_hint=True
        ),
    )
    async def verify_artifact(
        module_dir: str, public_key: str | None = None, require_marketplace: bool = False
    ) -> VerifyResult:
        """Re-hash a compiled artifact against its manifest and recompute the digest.

        Hashes the parquet files and the artifact digest, and every other file the
        manifest records that is on disk: authored inputs, README, logo, provenance,
        derived sidecars and logs. `checked` lists what was hashed and `not_checked`
        what was not, with why: absent from the directory, or not reached because the
        artifact itself failed first. Past the artifact, every bad file is named. The manifest's
        identity (`canonical_id`, curator, authors) is in no hash, so a verified
        artifact can still carry a rewritten identity.

        `signature_checked` is true only when a signature was compared with
        `public_key`. Without a key, or on a manifest carrying no signature (none
        this plugin compiles or the registry serves carries one today), it is false.
        """
        target = resolve_dir(module_dir, settings)
        manifest_path = target / "manifest.json"
        if not manifest_path.is_file():
            raise ToolError(f"No manifest.json in {target}.")

        manifest = await run_sync(lambda: read_manifest(manifest_path))
        identity = getattr(manifest, "identity", None)
        artifact = getattr(manifest, "artifact", None)
        key = public_key or None
        artifact_label, parts, not_checked = _verify_coverage(target, manifest)
        checked = [artifact_label, *parts.values()]

        def run(
            with_key: str | None,
            only: frozenset[str] | None = None,
            subject: ModuleManifest = manifest,
        ) -> str | None:
            # `only` None hashes every part on disk; a set hashes those parts alone.
            # `subject` is the manifest, or a copy whose one part lists a single file.
            chosen = set(parts) if only is None else set(only)
            switches = {flag: part in chosen for part, flag in _VERIFY_SWITCHES.items()}
            try:
                verify_manifest(
                    target,
                    subject,
                    require_marketplace=require_marketplace,
                    public_key=with_key,
                    **switches,
                )
            except IntegrityError as exc:
                return str(exc)
            return None

        def result(verified: bool, signature_checked: bool, message: str) -> VerifyResult:
            return VerifyResult(
                verified=verified,
                module_dir=str(target),
                artifact_digest=getattr(artifact, "digest", None),
                canonical_id=getattr(identity, "canonical_id", None),
                signature_checked=signature_checked,
                checked=checked,
                not_checked=not_checked,
                message=message,
            )

        def localize() -> str | None:
            # F250: the full run raised at its first mismatch, so what came after it is
            # unhashed. The artifact alone first: if it fails, nothing past it is reached;
            # if it holds, each part alone, so every bad file is named and not only one.
            base = run(None, frozenset())
            if base is not None:
                checked[:] = [artifact_label]
                for part in parts:
                    not_checked[part] = (
                        "not reached: verification stops at the first mismatch, and the "
                        "artifact failed before this was hashed"
                    )
                return base
            failures: list[str] = []
            for part in parts:
                failure = run(None, frozenset({part}))
                if failure is None:
                    continue
                entries = list(getattr(manifest, part, None) or []) if part in _LISTED_PARTS else []
                if len(entries) < 2:
                    failures.append(failure)
                    continue
                # F254: upstream stops at the first bad file of a part too, so a part that
                # failed is hashed again one file at a time, each against upstream's own
                # check on a copy listing that file alone. Each call re-hashes the parquet
                # set as well: the cost of naming every file is paid only on a failure.
                for entry in entries:
                    single = manifest.model_copy(update={part: [entry]})
                    one = run(None, frozenset({part}), single)
                    if one is not None:
                        failures.append(one)
            return "; ".join(failures) or None

        failure = await run_sync(lambda: run(None))
        if failure:
            return result(False, False, await run_sync(localize) or failure)
        if key is None:
            return result(
                True,
                False,
                "Every file listed in `checked` re-hashed and the digest recomputed. The "
                "SIGNATURE was not checked — pass public_key to check it.",
            )
        if getattr(manifest, "signature", None) is None:
            return result(
                False,
                False,
                "A public_key was given but the manifest carries no signature, so nothing "
                "was compared. The hashes in `checked` matched.",
            )
        failure = await run_sync(lambda: run(key))
        if failure:
            return result(False, True, failure)
        return result(
            True,
            True,
            "Every file listed in `checked` re-hashed, the digest recomputed, and the "
            "signature over it verified with the key given.",
        )

    # ----------------------------------------------------------------- #
    # Resource + prompt
    # ----------------------------------------------------------------- #
    @mcp.resource("resource://just-dna/tables")
    def tables_resource() -> str:
        """The table kinds and the composition rule, as markdown."""
        lines = [
            "# just-dna table kinds",
            "",
            _COMPOSITION_NOTE,
            "",
            "| CSV | Row subject | Keyed on | Collides by |",
            "|---|---|---|---|",
        ]
        for name in sorted(draft.DRAFTABLE):
            # `_subject_for`, not a bare `.get`: a deprecated spelling follows the
            # canonical one to its entry, so `sources.csv` describes itself rather than
            # rendering two em-dashes in a table an author is reading to choose a kind.
            key, rule = _key_for(name)
            lines.append(f"| `{name}` | {_subject_for(name)} | `{key}` | {rule or '—'} |")
        lines += [
            "",
            "Machine-produced sidecars (read them, never hand-finish them): "
            + ", ".join(f"`{name}`" for name in _PRODUCED_CSVS)
            + ". `describe_machine_table` answers the columns of any of them. That list is "
            "derived from the installed toolchain rather than written here, so it grows when "
            "upstream adds a fact table. `licensing.csv` is a table kind of its own, listed "
            "above: it is the one fact sidecar you write by hand, and the only table the "
            "compile licence gate reads. It was called `sources.csv` before 0.6; both "
            "spellings read, only the new one is created, and a module carrying both is "
            "refused rather than merged.",
            "",
            f"Generated by just-dna-format {schema_versions().format_version} and "
            f"just-dna-compiler {schema_versions().compiler_version}. Compare those against "
            "what you installed: an older pair means a stale process is serving this.",
        ]
        return "\n".join(lines)

    @mcp.prompt
    def create_module(topic: str = "a trait or gene of interest") -> str:
        """Prompt template: author a new just-dna module end to end."""
        return (
            f"Author a just-dna annotation module about {topic}.\n\n"
            "Work in this order and do not skip ahead:\n"
            "1. Decide the table kind from the row's subject (`list_tables`), and "
            "check the registry for an existing module first (`registry_search`).\n"
            "2. `scaffold_module`, then replace every <<REPLACE>> in module_spec.yaml.\n"
            "3. Author rows. Prefer the rsID alone and let enrichment find the "
            "coordinate — an rsid-only row cannot carry a coordinate mistake. If you "
            "must author a coordinate, `start` is the 1-based VCF position: paste it, "
            "never subtract one.\n"
            "4. `lint_rows` on the text before writing it; act on the refusals yourself.\n"
            "5. `validate_module(strict=true)`, then `enrich_module` "
            "for coordinates and the ref check, then `compile_module(strict=true)`.\n"
            "6. Read the warnings on every green run.\n\n"
            "Never invent a PMID, never fill a cell from the source that checks it, "
            "and drop a row you cannot justify rather than picking a value to make "
            "the compile pass."
        )
