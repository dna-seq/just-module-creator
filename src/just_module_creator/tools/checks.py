"""ESSENTIALS (network) — put a question to a registry, and record that it was put.

Split out of ``research.py`` under `RM9`. That module opens by promising that
**no tool in it writes to a spec directory**, and the promise was true, load-bearing
and quietly costing something: a check that leaves no trace is indistinguishable, to
everyone downstream, from a check nobody ran.

The alternative was to narrow the promise to "writes no authored cell" — upstream's
own wording. It was rejected deliberately: a module whose opening sentence is a
literal claim keeps it literal, and a boundary a reader can rely on beats one
qualified by an exception. **Nothing about the tiers moved with the split.** The tier
line is cost, not read-versus-write, and a check bounded by one spec directory is
cheap, so these stay essentials.

**What gets written is an attestation, never a value.** `verification.json` records
that the question was put and over how many rows. It is not a cell, not a
correction, and not a pass — a green record says the comparison ran, and says
nothing about whether the answer was right. The distinction is the whole reason the
file exists: `RM45`/`RM72` upstream, and `F33`'s shape here, where our own pin was
what kept an author off a surface that already worked.

Three rules inherited from the enricher's own CLI, each of which looks like an
oversight until it is read as a decision:

* **A check that does not APPLY is not a check that was skipped.** A module with no
  `variants.csv` has no gene or trait for these checks to have an opinion about.
  Recording one would mine a nonce and create a `verification.json` on a module that
  never asked for one, so nothing is written and the report says why.
* **An outage is attested too, and that is the run where it matters most.** When the
  registry never answers, the report comes back empty — and an empty report with no
  record reads exactly like a clean one. `unreachable_records` is what keeps those
  apart.
* **One call for every record.** The proof-of-work binds the whole document, so a
  per-check write would pay it three times for one guarantee.
"""

from __future__ import annotations

import dataclasses
import json
from collections import Counter
from pathlib import Path
from typing import Any

from anyio.to_thread import run_sync
from fastmcp import Context, FastMCP
from fastmcp.exceptions import ToolError
from just_dna_enricher.acmg import (
    AcmgListUnavailable,
    AcmgReport,
    AcmgSfError,
    verify_acmg_sf,
)
from just_dna_enricher.acmg import verification_record as acmg_record
from just_dna_enricher.alphagenome_check import CHECK as IMPACT_CHECK
from just_dna_enricher.alphagenome_check import (
    DEFAULT_REFINEMENT_CAP,
    ClientAbsence,
    VariantImpactError,
    load_module_variants,
)
from just_dna_enricher.alphagenome_check import check_variant_impact as check_variant_impact_
from just_dna_enricher.clinpgx import ClinPgxEnrichmentError, enrich_clinpgx
from just_dna_enricher.drafting import drafted_unchanged
from just_dna_enricher.drug_labels import (
    DIPLOTYPES_CSV,
    PHARM_VARIANTS_CSV,
    DrugLabelError,
    arm_summary,
)
from just_dna_enricher.drug_labels import check_drug_labels as check_drug_labels_
from just_dna_enricher.expression import ExpressionUnavailable
from just_dna_enricher.identifiers import (
    NOT_PRESENT,
    IdentifierUnavailable,
    authored_identifiers,
    unreachable_records,
    verification_records,
)
from just_dna_enricher.identifiers import (
    check_identifiers as _check_identifiers,
)
from just_dna_enricher.licensing import CLINPGX_TERMS, LicenseRefusal, read_sources_file
from just_dna_enricher.litvar import LitvarError
from just_dna_enricher.litvar import check_literature_coverage as check_literature_coverage_
from just_dna_enricher.litvar import verification_records as litvar_records
from just_dna_enricher.pgx import PgxEnrichmentError, enrich_pgx
from just_dna_enricher.strchive import (
    REPEAT_ALLELES_CSV,
    StrchiveError,
)
from just_dna_enricher.strchive import check_repeat_bands as check_repeat_bands_
from just_dna_enricher.verification import record_verification
from just_dna_enricher.verification import skipped as acmg_skipped
from just_dna_format.binning import format_group_key
from just_dna_format.layout import sidecar_write_path
from just_dna_format.pgx import AlleleFunctionRow
from just_dna_format.sources import taints_commercial_use
from just_dna_format.spelling import gene_key
from mcp.types import ToolAnnotations

from just_module_creator import compare, litcov
from just_module_creator.logging_setup import get_logger
from just_module_creator.models import (
    AcmgReportModel,
    AcmgVerdictRow,
    BandDifference,
    ClinPgxCheckReport,
    DrugLabelReport,
    EvidenceConflictRow,
    FunctionConflictRow,
    IdentifierReport,
    IdentifierStatus,
    IdentifierTally,
    ImpactFindingRow,
    LabelDifferenceRow,
    LabelVerdictRow,
    LiteratureCoverageReportModel,
    LocusCoverageRow,
    PgxCheckReport,
    RepeatBandReport,
    UnansweredVariant,
    UnaskedLocusRow,
    VariantImpactReport,
)
from just_module_creator.net import (
    ATLAS_INTERVAL,
    StoppableGate,
    atlas_absence,
    new_atlas_client,
    until_stopped,
)
from just_module_creator.settings import Settings
from just_module_creator.tools._shared import (
    narrate,
    normalize_declared_use,
    offline_for,
    resolve_dir,
    resolve_source,
)

log = get_logger()

#: Why no attestation was written. Never an empty string — a caller reading
#: `attested=false` is owed the reason in the same breath, because "did not apply"
#: and "the write failed" are different facts about the module.
NOT_APPLICABLE = (
    "no authored table carries a gene, trait_efo_id or pgs_id column — the check does not "
    "apply, which is not a skip, so no verification.json was created"
)

#: The columns upstream's rosters read (S86 widened them past `variants.csv`).
_ID_COLUMNS = ("gene", "trait_efo_id", "pgs_id")


def _id_tables_present(spec_dir: Path) -> set[str]:
    """Authored tables present that carry an id column, read or not.

    Upstream's own rosters, so the set of tables that count is theirs. A table that is there
    but would not parse (or collides with its other spelling) counts: the check applies, and
    upstream reports it as unread. Only `NOT_PRESENT` means absent.
    """
    present: set[str] = set()
    for column in _ID_COLUMNS:
        roster = authored_identifiers(spec_dir, column)
        present.update(roster.read)
        present.update(name for name, why in roster.not_read.items() if why != NOT_PRESENT)
    return present


#: F135: what unblocks a skipped gene/chromosome comparison. Upstream reads a row's
#: chromosome from an authored `chrom` or from `resolution.csv` and fetches none itself,
#: so an rsID-only row, the triage default, has none until resolution exists. Keyed on
#: the skip being set, never on its wording, which is upstream's to change.
_GENE_LOCUS_UNBLOCK = (
    "The gene/chromosome comparison did not run (gene_locus_check_skipped says why). It "
    "reads each row's chromosome from an authored chrom or from resolution.csv, and an "
    "rsID-only row has neither until it is resolved: run enrich_module, which writes "
    "resolution.csv from the rsIDs, then call check_identifiers again. If you later drop "
    "rows, refresh_sidecar('resolution.csv') so the dropped ones do not ride along. A "
    "resolution.csv that is present but unreadable needs fixing first."
)


def _resolution_would_unblock(report: object) -> bool:
    """Whether running enrich_module could let the skipped gene/chromosome comparison run.

    Only when the skip is about a variant's chromosome: `variants.csv` rows were read and HGNC
    placed at least one authored gene. With no `variants.csv` rows, no gene, or no chromosome
    from HGNC, resolution changes nothing, and offering it sends the agent round a loop
    (F176). Read off the report's structure, never the skip's wording, which is upstream's.
    """
    if not getattr(report, "gene_loci_not_checked", None):
        return False
    if "variants.csv" not in (getattr(report, "gene_tables_read", None) or []):
        return False
    return any(getattr(g, "chromosome", None) for g in getattr(report, "genes", None) or [])


#: The states that mean "this identifier is current". Everything else is flagged —
#: including `unchecked`, a trait whose prefix this check cannot resolve, because a
#: check that could not run is not a check that passed.
#:
#: **One predicate, three consumers.** The `stale` summary, the filtered rosters and
#: the counts all read `_flagged` below. Two of them restating the same set is how a
#: counted claim and the list it counts drift apart, which is the shape this file's own
#: history is full of.
#: `known` is the PGS Catalog's clean state, and it joins the ontology ones rather than
#: getting a predicate of its own: no gene or trait verdict can be `known`, so one
#: `_flagged` still answers for all three halves. Without it every PGS row would read as
#: needing attention — the tally would be honest about nothing.
_CURRENT_STATES = frozenset({"approved", "current", "known"})


def _flagged(status: IdentifierStatus) -> bool:
    """Whether this verdict needs somebody's attention."""
    return status.state not in _CURRENT_STATES


def _tally(statuses: list[IdentifierStatus], asked: bool) -> IdentifierTally:
    """Counts for one half — all null when the half was not asked.

    `asked=False` is not `checked=0`: one says nothing was established about the genes
    in this module, the other says the module has none. Collapsing them would let a
    narrowed run read as a clean one.
    """
    if not asked:
        return IdentifierTally()
    flagged = sum(1 for s in statuses if _flagged(s))
    return IdentifierTally(checked=len(statuses), clean=len(statuses) - flagged, flagged=flagged)


def _statuses(report: object) -> tuple[list[IdentifierStatus], list[IdentifierStatus]]:
    """Upstream's two report halves, projected field-for-field."""
    genes = [
        IdentifierStatus(
            identifier=g.symbol,
            kind="gene",
            state=g.state,
            current=g.current,
            label=g.hgnc_id,
        )
        for g in getattr(report, "genes", []) or []
    ]
    traits = [
        IdentifierStatus(
            identifier=t.curie,
            kind="trait",
            state=t.state,
            current=t.replaced_by,
            label=t.label,
        )
        for t in getattr(report, "traits", []) or []
    ]
    return genes, traits


def _pgs_statuses(report: object) -> list[IdentifierStatus]:
    """The PGS half, projected into the same shape as the other two.

    **This half was running and reaching nobody.** Upstream's `check_identifiers` takes
    `check_pgs=True` by default and `verification_records` writes a PGS record on the same
    default — so before this existed the module was attested as having had its accessions
    checked while the answer reached no field of ours. An attestation for a check whose
    result the caller never sees is worse than not running it.
    """
    return [
        IdentifierStatus(
            identifier=s.pgs_id,
            kind="pgs",
            state=s.state,
            current=None,
            label=s.name,
        )
        for s in getattr(report, "pgs", []) or []
    ]


def _pgs_drift_lines(report: object) -> list[str]:
    """One sentence per drifted cell, in upstream's own terms.

    Named rather than corrected: the Catalog re-releases, so a disagreement may be the
    module being current against a record that moved under it.
    """
    comparison = getattr(report, "pgs_metadata", None)
    return [
        f"{d.pgs_id} {d.field_name}: authored {d.authored!r}, the Catalog now publishes "
        f"{d.published!r}"
        for d in (getattr(comparison, "drift", []) or [])
    ]


def _attest(records: list, target: Path) -> tuple[bool, str | None]:
    """Write the records, and report a failed write rather than losing the check.

    The check itself already succeeded and its findings are in hand. An attestation
    failure must not be raised as though the check had failed — that would tell the
    author about the wrong problem, which is the distinction the enricher's own
    "CHECKED, BUT NOT ATTESTED" message exists to draw. `OSError` sits beside the
    translated error because `record_verification` translates only a sidecar
    collision, so a read-only spec directory arrives untranslated.
    """
    try:
        record_verification(records, target, error=ToolError)
    except (ToolError, OSError) as exc:
        log.warning("checked, but not attested: %s", exc)
        return False, f"the check ran and is reported above; writing the record failed: {exc}"
    return True, None


def _record(target: Path, check: str) -> dict | None:
    """The record `verification.json` now carries for `check`, or `None`.

    The two PGx passes attest themselves — `pgx._attest` and `clinpgx._attest` write
    the file on `write=True` — so the wrapper must not write a second record. What it
    can honestly report is what is on disk afterwards, read back rather than inferred
    from the call having returned: a pass that declined to mint a record on a module
    with nothing in scope returns normally and leaves the file untouched.

    Read where upstream writes it, `sidecar_write_path`: a split module's record is in
    `derived/`, and reading only the root reported it unattested (RM178's second auditor).
    """
    path = sidecar_write_path(target, "verification.json")
    if not path.exists():
        return None
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return next(
        (r for r in document.get("records", []) if isinstance(r, dict) and r.get("check") == check),
        None,
    )


def _recorded(target: Path, check: str) -> bool:
    """Whether `verification.json` now carries a record for `check` (see `_record`)."""
    return _record(target, check) is not None


def _coverage_gaps(not_asked: list[litcov.UnaskedLocus], not_read: dict[str, str]) -> str:
    """What the literature-coverage counts leave out, said beside them (F234).

    A table that is simply absent is no gap; one present and unreadable hides its loci.
    """
    gaps = ""
    if not_asked:
        named = ", ".join(
            locus.locus + (f" ({'/'.join(locus.resolved_rsids)})" if locus.resolved_rsids else "")
            for locus in not_asked[:5]
        )
        more = f" and {len(not_asked) - 5} more" if len(not_asked) > 5 else ""
        gaps += (
            f" {len(not_asked)} locus/loci authored by coordinate with no rsID were not asked "
            f"({named}{more}): the pass asks by rsID only, so they are in no count here and not "
            "in the record's `subjects`; nothing about their literature is established. "
            "`literature_search(rsid=...)` asks one by hand where `resolution.csv` names an rsID."
        )
    unread = {name: why for name, why in sorted(not_read.items()) if why != "not present"}
    if unread:
        gaps += (
            " Not read, so their loci are counted nowhere: "
            + "; ".join(f"`{name}` ({why})" for name, why in unread.items())
            + "."
        )
    return gaps


def _edited_draft_note(spec_dir: Path, source: str, dataset: str | None) -> str:
    """Say that a count includes drafter copies, when it does (F228, our half).

    Upstream skips a leg whose rows are still the drafter's copies of the release it reads,
    and runs it over every row once one checked cell moves: the edited rows are real
    comparisons, the rest agree by construction, and nothing counts them (the draft digest
    is one hash over the table). Same conjunction as upstream's skip: the licence row names
    this release, and the digest no longer matches (`drafted_unchanged` is False, not None).
    """
    if not dataset:
        return ""
    recorded = [
        row
        for row in read_sources_file(spec_dir)
        if row.source == source and row.layer == "annotation" and (row.draft_digest or "").strip()
    ]
    if not recorded or any((row.dataset or "").strip() != dataset for row in recorded):
        return ""
    if drafted_unchanged(spec_dir, source, recorded) is not False:
        return ""
    return (
        f" This module was drafted from {source} {dataset}, the release just read, and a "
        "checked cell has moved since, so every row was compared: rows still as the drafter "
        "wrote them agree by construction, and nothing records how many there are. Only the "
        "rows somebody changed are independent comparisons."
    )


def _legs_that_compared(record: dict | None, routes: dict[str, str]) -> list[str]:
    """The PGx legs that put a comparison, as upstream's own record states them (F124).

    `routes` names every leg that *answered*, and that includes a leg upstream found
    tautological: the module's values were drafted from the very release it read, so
    it answered with a copy and compared nothing. Upstream keeps that leg out of its
    record, whose `source` is set exactly when one authority compared (`pgx._attest`'s
    documented contract) and is `None` when both did. Read from the record's field, not
    from the warning's wording, which is the F125 trap.
    """
    if record is None or record.get("skipped"):
        return []
    source = record.get("source")
    return [source] if source else sorted(routes)


def _functions_stated(spec_dir: Path) -> int | None:
    """How many alleles state a function, `defaults:` folded in. None: the table is unreadable."""
    table = compare.authored_tables(spec_dir).get("allele_function.csv")
    if table is None or not table.readable:
        return None
    return len(
        {
            (gene_key(row.gene), row.allele)
            for row in table.rows
            if isinstance(row, AlleleFunctionRow) and row.function_status is not None
        }
    )


def _pgx_next_step(
    *,
    compared: int,
    stated: int | None,
    conflicts: list[FunctionConflictRow],
    legs: list[str],
) -> str:
    """What the comparison found, and what it did not reach (F280)."""
    if not compared:
        return (
            "Nothing was compared — read `skipped`, `skipped_offline` and `warnings`. An empty "
            "conflicts list here is not agreement."
        )
    against = ", ".join(legs)
    if conflicts:
        # One cell, however many legs answered: PharmVar repeats CPIC's function (F281).
        cells = {(c.gene, c.allele) for c in conflicts}
        sources = sorted({s for c in conflicts for s in (c.source, *c.also)})
        said = (
            f"{len(cells)} authored function(s) differ from "
            f"{', '.join(sources)}. Neither side is authoritative: "
            "check both, and change a cell only on evidence that outranks the source — "
            "`record_override` keeps the reason."
        )
    else:
        said = f"{compared} authored function(s) compared against {against} and none differs."
    if stated is not None and stated > compared:
        # Upstream (RM581) drops an allele a source names with no function, as it drops one it
        # does not name: both land here, and this sentence must not pick one cause.
        said += (
            f" {stated - compared} more authored function(s) were not checked: no source read "
            "states a function for them. A source may name the allele and grade no function "
            "(PharmVar's `function not assigned`), state a word this check cannot read (named "
            "in `warnings`), or name none of them spelled that way."
        )
    return said


def _by_gene(verdicts: object) -> list[AcmgVerdictRow]:
    """Upstream's own gene grouping, projected.

    `AcmgReport.by_gene` yields `(gene, rows, message)`; every verdict is a statement
    about a gene, so a per-row list would print one sentence once per variant in it.
    That is §5's aggregate-repeated-warnings rule, and upstream already does the
    grouping — re-deriving it here would put a second wording in front of one finding.
    """
    return [
        AcmgVerdictRow(gene=gene, rows=list(rows), message=message)
        for gene, rows, message in AcmgReport.by_gene(verdicts)  # type: ignore[arg-type]
    ]


def _acmg_stated(report: AcmgReport) -> int:
    """Rows that state an `acmg_sf` (true or false); blank is not a statement."""
    return sum(1 for v in report.verdicts if v.authored is not None)


def _acmg_next_step(
    report: AcmgReport,
    mismatches: list[AcmgVerdictRow],
    unverifiable: list[AcmgVerdictRow],
    notes: list[AcmgVerdictRow] | None = None,
) -> str:
    """What the author has to decide, with the stale-list case named first."""
    if unverifiable:
        return (
            f"{len(unverifiable)} gene(s) disagree in a way the list cannot settle — read "
            "these first. ACMG republishes, so the module may be current against a list "
            "that moved under it; conforming a row to a stale archive is the failure this "
            "check must not cause. `record_override` is what keeps the reason when a row "
            "outranks the list."
        )
    if mismatches:
        return (
            f"{len(mismatches)} gene(s) state an acmg_sf the list disagrees with. Nothing "
            "was written: check both sides, because the row may be right and the archive "
            "behind. A change here is a decision, not a repair."
        )
    if not report.version:
        return (
            "No list version was recorded, so nothing was actually compared — that is not "
            "a pass. Read `skipped` and `warnings`."
        )
    # F210: with nothing stated, "every stated value agrees" could not have failed, and
    # the blank cells on listed genes are the one decision this run surfaced.
    stated = _acmg_stated(report)
    if stated:
        head = (
            f"All {stated} stated acmg_sf value(s) agree with the list, and verification.json "
            "records it."
        )
    else:
        head = (
            "No row states an acmg_sf, so nothing was compared against the list; "
            "verification.json records the question as put."
        )
    if notes:
        genes = ", ".join(n.gene or "?" for n in notes)
        head += (
            f" Decide for {genes}: on the list, and the cell is blank. Set acmg_sf=true if the "
            "module means to carry the flag; leaving it blank states nothing. That choice is "
            "the author's, never the list's to fill."
        )
    return head


#: Every `DrugLabelResult` field, and the report field that carries it (RM175). The
#: property `contested` is not a field: `findings` names each contested subject.
#: `tests/test_checks.py` holds the keys to upstream's dataclass, so a field upstream adds
#: fails there rather than being dropped here.
DRUG_LABEL_FIELDS: dict[str, str] = {
    "findings": "findings",
    "compared": "compared",
    "withheld": "withheld",
    "verdicts": "verdicts",
    "tier_subjects": "tier_subjects",
    "unnamed_alleles": "unnamed_alleles",
    "unstated_labels": "unstated_labels",
    "concordance_arms": "concordance_arms",
    "position_arms": "position_arms",
    "unknown_levels": "unknown_levels",
    "warnings": "warnings",
    "mode": "mode",
    "declared_use": "declared_use",
    "dataset": "dataset",
    "regulators": "regulators",
    "not_checked": "not_checked",
}

#: The record `check_drug_labels` writes, upstream's key.
LABEL_CHECK = "regulator_label_agreement"


def _label_next_step(report: DrugLabelReport) -> str:
    said = _label_reading(report)
    if report.record_unchanged:
        said += _kept_record_note(LABEL_CHECK, report.recorded_at, "`not_checked`")
    return said


def _kept_record_note(check: str, recorded_at: str | None, outcome: str) -> str:
    """What an unchanged record says, and what it does not (F332).

    Upstream's `record_verification` keeps an earlier answer when this run only skipped (RM72),
    and restamps the document's envelope at every write. So the file reads freshly produced while
    its record is the earlier run's: say whose run the record describes, and that the envelope
    dates the document. Which run the record should describe is upstream's merge rule, not ours.
    """
    return (
        f" verification.json's `{check}` record is still the one checked at {recorded_at}: this"
        " call did not replace it (a skip never displaces an earlier answer while the authored"
        f" rows stand), so its counts describe the run at {recorded_at}, not this one, unless this"
        " call wrote the same record within that second. The file's envelope (`produced_at`,"
        " `producer`) is restamped at every write and dates the document, not that record. This"
        f" run's own outcome is {outcome} above."
    )


def _label_reading(report: DrugLabelReport) -> str:
    if report.not_checked == "not_permitted":
        return (
            "Not compared: ClinPGx forbids sale and the declared `use` does not permit it. "
            'Declare `use="non_commercial"` if that describes the module.'
        )
    if report.not_checked == "nothing_to_check":
        # RM178: no label could answer this module, so no lane would change the answer.
        return (
            "Not compared: the module states no gene + drug claim (no `diplotypes.csv` or "
            "`pharm_variants.csv`, or neither names a drug), so no drug label speaks to it. "
            "This check does not apply; that is not agreement, and no cache changes it."
        )
    if report.not_checked is not None:
        return (
            f"Not compared: `{report.not_checked}`. Read `warnings`; `provision_caches` builds "
            "the `drug_labels` lane. An empty findings list here is not agreement."
        )
    if not report.compared:
        return (
            f"No label reaches any of the module's claims ({len(report.withheld)} withheld). "
            "That is no evidence either way, not agreement."
        )
    if report.findings:
        return (
            f"{len(report.findings)} difference(s) over {len(report.compared)} claim(s) "
            "compared. Regulators disagree with each other as well as with curators, so "
            "neither side is authoritative and nothing here fails a compile. Change a "
            "recommendation only on evidence that outranks the labels; `record_override` "
            "keeps the reason."
        )
    return (
        f"{len(report.compared)} claim(s) compared and none differs. Read `arm_summary`: "
        "an `unplaced` position is a verdict the check declined to reach, not agreement."
    )


#: Every `VariantImpactResult` field, and the report field that carries it (RM175). The
#: property `subjects` is not a field and is carried explicitly; upstream's result has no
#: skip field, so `skipped` is read back from the record. `tests/test_checks.py` holds the
#: keys to upstream's dataclass.
IMPACT_FIELDS: dict[str, str] = {
    "findings": "findings",
    "decided": "decided",
    "refined": "refined",
    "unanswered": "unanswered",
    "straddling": "straddling",
    "warnings": "warnings",
    "mode": "mode",
    "threshold": "threshold",
    "dataset": "dataset",
    "sides": "sides",
}


#: Upstream's reason for a row it never looked up (compiler RM630, 0.13; our F305 part 2): an
#: rsID-only row `resolution.csv` places at no usable locus, or whose genotype calls none of the
#: locus's ALTs. `absent_from_snapshot` now means looked up and absent, and nothing else.
UNPLACED = "unplaced"


#: What each skip key our client factory hands upstream means, in this tool's words. Since
#: enricher 0.15 (RM689, RM711, our S271 and F327) the key itself says why a straddling run had
#: no Atlas client, where 0.14 recorded every cause as `offline`.
NO_CLIENT_CAUSES: dict[str, str] = {
    "no_credential": "this run was online and no usable `ALPHAGENOME_API_KEY` is set "
    "(missing, or one the Atlas rejected: `warnings` says which)",
    "unreachable": "the Atlas did not answer the handshake (the first warning)",
    "no_client": "no Atlas client could be built on this machine",
}


def _impact_next_step(report: VariantImpactReport) -> str:
    return _impact_reading(report)


def _impact_reading(report: VariantImpactReport) -> str:
    if not report.subjects and not report.warnings:
        return (
            "variants.csv has no rows, so the check does not apply and nothing was recorded. "
            "That is not a skip and not agreement."
        )
    if not report.subjects:
        return (
            "Not compared: no AVI snapshot was read; `warnings` says why. The built snapshot "
            'is published on the Hub: `provision_caches(lanes=["alphagenome_avi"])` pulls '
            "it (about 30 GB), or point `snapshot` at one you built. Nothing here is a verdict "
            "on the module." + _impact_record_note(report)
        )
    # `subjects` counts distinct labels; `decided` and `unanswered` hold one entry per scored
    # allele or row, and since RM630 an rsID-only row is labelled by its rsID, so one label can
    # repeat, and can be decided for one row and unanswered for another. Both halves of the
    # sentence count labels, and an overlap is counted: where the halves add past `subjects`,
    # the sentence names by how much.
    decided = set(report.decided)
    head = (
        f"{len(decided)} of {report.subjects} variant label(s) decided by the local "
        f"snapshot ({report.dataset or 'release unknown'})."
    )
    if len(report.decided) != len(decided):
        head += (
            f" `decided` holds {len(report.decided)} entries, one per scored allele, so a "
            "variant scored at two alleles or by two genotype rows repeats its label; it "
            "counts once in `subjects` and the attestation."
        )
    if report.unanswered:
        silent = {u.variant for u in report.unanswered}
        reasons = ", ".join(f"{n} {why}" for why, n in sorted(report.unanswered_by_reason.items()))
        head += (
            f" No answer for {len(silent)} label(s) ({len(report.unanswered)} entries: "
            f"{reasons}). None of these is a low score."
        )
        if both := sorted(decided & silent):
            # Upstream lists a decided row again when a threshold it could not refine falls in
            # its interval (`offline`, `no_client`); a second row of one variant does it too.
            head += (
                f" {len(both)} label(s) are in both `decided` and `unanswered` "
                f"({', '.join(both[:5])}{' and more' if len(both) > 5 else ''}): a decided row "
                "left unrefined, or another row of the same variant with no answer."
            )
    if unplaced := report.unanswered_by_reason.get(UNPLACED):
        head += (
            f" {unplaced} {UNPLACED} entries were never looked up: `resolution.csv` places their "
            "rsID at no usable locus, or the row's genotype calls none of the locus's ALTs (a "
            "reference-homozygous row, for one)."
        )
    # F334: each finding is glossed by its kind. The `ref_mismatch` sentence once followed any
    # finding, so a key the Atlas rejected (`refused`, upstream's reason in `detail`) sent the
    # author to re-check a row the Atlas never looked at.
    kinds = Counter(f.kind for f in report.findings)
    if kinds["ref_mismatch"]:
        head += (
            f" {kinds['ref_mismatch']} `ref_mismatch` finding(s) from the Atlas: the row's "
            "identity is wrong, not its score. A model's score is evidence, never authority "
            "over an authored `weight`; change a row only on a reason that outranks it, and "
            "`record_override` keeps that reason."
        )
    if kinds["refused"]:
        said = next(f.detail for f in report.findings if f.kind == "refused")
        head += (
            f" The Atlas declined {kinds['refused']} request(s) and looked at no row "
            f"(`refused`): {said.rstrip('.')}. Nothing about the module was checked; if it "
            "names the key, repair `ALPHAGENOME_API_KEY` where the server's environment sets it, "
            "and run the check again."
        )
    other = sorted(k for k in kinds if k not in {"ref_mismatch", "refused"})
    if other:
        head += (
            f" {sum(kinds[k] for k in other)} other finding(s) ({', '.join(other)}): read each "
            "`detail`; none of them is a low score."
        )
    if report.threshold is None:
        head += (
            " No `threshold` was given, so nothing was refined; pass one to ask the Atlas "
            "about the rows whose interval spans it."
        )
    elif report.decided and not report.straddling:
        # F327: on the snapshot the tester read, 2,001 of 41,474 knots are intervals, the widest
        # about 0.0007 PHRED, so round thresholds straddled nothing and the run read `decided`
        # with no word that the Atlas leg could not have fired. Gated on `decided`: with no row
        # scored, nothing could straddle and the head already says so. A row's score and
        # interval are upstream's field (compiler RM658), not a reader of ours; the threshold
        # prints as given (`repr`), since `:g` rounds inside an interval this narrow.
        head += (
            f" PHRED {report.threshold!r} lies inside no scored row's knot interval, so the "
            "Atlas was asked nothing: at this threshold the snapshot decides each scored row "
            "on its own, and no refinement was skipped. Only a threshold inside a row's "
            "interval asks; this report does not carry a row's score or interval to aim one by "
            "(upstream's per-allele sides, compiler RM658)."
        )
    return head + _impact_record_note(report)


def _impact_record_note(report: VariantImpactReport) -> str:
    if report.record_unchanged:
        return _kept_record_note(IMPACT_CHECK, report.recorded_at, "`skipped` and `unanswered`")
    if report.skipped in NO_CLIENT_CAUSES:
        return (
            f" Recorded as skipped (`{report.skipped}`): {NO_CLIENT_CAUSES[report.skipped]}, so "
            "the straddling rows were not refined. The record's `detail` keeps upstream's cause."
        )
    if report.skipped:
        return f" Recorded as skipped (`{report.skipped}`)."
    return ""


def register_checks(mcp: FastMCP, settings: Settings) -> None:
    """Register the checks that put a question and record having put it."""

    @mcp.tool(
        annotations=ToolAnnotations(
            title="Check identifiers",
            # It writes `verification.json` — an attestation, never an authored
            # cell. Claiming read-only here would be the same lie the split exists
            # to avoid.
            read_only_hint=False,
            idempotent_hint=True,
            open_world_hint=True,
        ),
    )
    async def check_identifiers(
        spec_dir: str,
        check_genes: bool = True,
        check_traits: bool = True,
        check_pgs: bool = True,
        detail: bool = False,
    ) -> IdentifierReport:
        """Check every gene symbol (HGNC), trait CURIE (OLS4) and `pgs_id` (PGS Catalog) is current.

        Reports rather than corrects: rewriting an authored value would destroy the
        evidence that the identifier moved, and a rename is exactly the kind of
        change an author needs to see rather than inherit. What it *does* write is
        `verification.json` — an attestation that the checks ran and over how many
        rows, never a value. A consumer holding the artifact has no other way to
        tell "asked and clean" from "never asked".

        `check_genes`, `check_traits` and `check_pgs` are recorded in the attestation,
        so narrowing a run narrows what the record claims. Turning one off does not
        make its half pass — it makes the record say it was not asked.

        **The PGS half answers three ways and `unrecognised` is the interesting one**:
        the Catalog holds no score under that accession, which is a different finding
        from a malformed one. `pgs_drift` names authored cells the Catalog now publishes
        differently — not applied, because the Catalog re-releases and the row may be
        the current side. `pgs_check_skipped` is separate from the gene and trait halves
        on purpose: an outage at the Catalog says nothing about HGNC or OLS4.

        **The verdict is the answer; the roster is the raw material.** By default
        `genes` and `traits` carry only the records that need attention, and
        `gene_tally` / `trait_tally` say how many were checked and how many agreed.
        A clean real module measured 325 gene records at roughly 95 characters each,
        every one of them `approved`, to report an empty `stale` — so the interesting
        fields arrived last, after 30 kB of agreement. Pass `detail=true` for the full
        roster when you actually want to read it. Nothing else changes with the flag:
        the same check runs, the same attestation is written, and the counts hold
        either way.

        **`gene_locus_conflicts` is the one to read even when `stale` is empty.**
        It names rows whose gene sits on a different chromosome than the row's own
        variant — a relationship that is false while both halves are individually
        true, so no per-identifier check can catch it. That pairing is what a
        machine-written summary produces: a real symbol beside an invented rsID
        that resolves anyway. And an empty list only means "nothing disagreed"
        while `gene_locus_check_skipped` is null; otherwise the comparison never
        ran, which is not a pass.
        """
        target = resolve_dir(spec_dir, settings)

        # Everything decidable WITHOUT a network is decided first, and the offline
        # ceiling comes after. Same order `registry_publish` uses for its naming
        # refusal and for the same reason: answering "you are offline" to a call
        # that could never have succeeded sends the caller to fix the wrong thing.
        if not check_genes and not check_traits and not check_pgs:
            raise ToolError(
                "All three halves are off, so there is no question to put. Enable check_genes, "
                "check_traits or check_pgs — an attestation for a check nobody asked for would "
                "assert nothing."
            )

        # Does not apply when no authored table that carries one of the three id columns
        # is present: nothing to have an opinion about, and writing a record would create
        # a `verification.json` on a module that never asked for one.
        #
        # F174: this used to key on `variants.csv` alone, from when upstream raised on a
        # missing one. Since S86 upstream reads every authored table carrying `gene` or
        # `trait_efo_id` and treats an absent `variants.csv` as a module shape, so a PGx-only
        # module (genes in `haplotypes.csv`, `diplotypes.csv`) was told "not applicable"
        # here while upstream checked it. The rosters below are upstream's own, read
        # locally and offline, so the two cannot disagree about which tables count.
        if not _id_tables_present(target):
            return IdentifierReport(
                spec_dir=str(target),
                # Every count null rather than zero: the check did not apply, so
                # nothing was established about this module's genes or traits — which
                # is a different claim from "it has none".
                gene_tally=_tally([], asked=False),
                trait_tally=_tally([], asked=False),
                genes=[],
                traits=[],
                stale=[],
                gene_locus_conflicts=[],
                gene_locus_check_skipped=None,
                pgs_tally=_tally([], asked=False),
                pgs=[],
                pgs_drift=[],
                pgs_release=None,
                pgs_check_skipped=None,
                attested=False,
                attestation_note=NOT_APPLICABLE,
                detail=detail,
            )

        if settings.offline:
            raise ToolError(
                "The server is configured offline (JMC_OFFLINE); this check needs HGNC and OLS4."
            )

        try:
            report = await run_sync(
                lambda: _check_identifiers(
                    spec_dir=target,
                    check_traits=check_traits,
                    check_genes=check_genes,
                    check_pgs=check_pgs,
                )
            )
        except ValueError as exc:
            # A `variants.csv` present but unreadable. Nothing is attested: there are
            # no bytes for an attestation to bind to and no question was reached,
            # which is the enricher's own reasoning on this path.
            raise ToolError(
                f"The rows could not be read, so no identifier check was put: {exc}"
            ) from exc
        except IdentifierUnavailable as exc:
            # The run a reader most needs a record for: the report would be empty, and
            # an empty report with no attestation reads exactly like a clean one.
            _attest(
                unreachable_records(
                    check_traits=check_traits, check_genes=check_genes, detail=str(exc)
                ),
                target,
            )
            raise ToolError(
                f"The identifier registries did not answer: {exc}. This is unreachable, not "
                f"absent — nothing about these identifiers has been established."
            ) from exc

        genes, traits = _statuses(report)
        attested, note = _attest(
            verification_records(
                report,
                check_traits=check_traits,
                check_genes=check_genes,
                check_pgs=check_pgs,
            ),
            target,
        )

        pgs = _pgs_statuses(report)
        skipped = getattr(report, "gene_loci_not_checked", None)
        stale = [
            f"{s.kind} {s.identifier}: {s.state}" + (f" -> {s.current}" if s.current else "")
            for s in genes + traits + pgs
            if _flagged(s)
        ]
        return IdentifierReport(
            spec_dir=str(target),
            # Counted off the FULL rosters, before either is trimmed below, so the
            # numbers describe the check rather than the answer's shape.
            gene_tally=_tally(genes, asked=check_genes),
            trait_tally=_tally(traits, asked=check_traits),
            genes=genes if detail else [g for g in genes if _flagged(g)],
            traits=traits if detail else [t for t in traits if _flagged(t)],
            stale=stale,
            # `str(conflict)` is upstream's own sentence, which already says which
            # chromosome each half claims and what to do about it. Reformatting it
            # here would put a second wording in front of one finding.
            gene_locus_conflicts=[str(c) for c in getattr(report, "gene_loci", []) or []],
            gene_locus_check_skipped=skipped,
            pgs_tally=_tally(pgs, asked=check_pgs),
            pgs=pgs if detail else [s for s in pgs if _flagged(s)],
            pgs_drift=_pgs_drift_lines(report),
            pgs_release=getattr(report, "pgs_release", None),
            # `pgs_not_checked` is a `(reason, detail)` pair upstream; the detail sentence
            # already names how many accessions had been answered when it stopped, so it
            # is carried rather than re-worded.
            pgs_check_skipped=(
                (getattr(report, "pgs_not_checked", None) or (None, None))[1] or None
            ),
            attested=attested,
            attestation_note=note,
            detail=detail,
            next_step=(
                _GENE_LOCUS_UNBLOCK if check_genes and _resolution_would_unblock(report) else None
            ),
            tables_read=sorted(
                {
                    *getattr(report, "gene_tables_read", []),
                    *getattr(report, "trait_tables_read", []),
                    *getattr(report, "pgs_tables_read", []),
                }
            ),
            tables_unreadable=dict(getattr(report, "unreadable_tables", {}) or {}),
        )

    # ----------------------------------------------------------------------- #
    # ACMG secondary findings
    # ----------------------------------------------------------------------- #
    # Wrapped 0.35.0. It is upstream's `check-acmg` and it was reachable here only as
    # `registry_check(acmg=True)` — a registry round-trip, a `target` and a token, to
    # answer a question about a directory on this disk. That is the shape §"Parity"
    # names: the surface knew the check existed and gave an author no way to run it.
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Check acmg_sf against the ACMG secondary-findings list",
            read_only_hint=False,  # writes verification.json — an attestation, not a cell
            idempotent_hint=True,
            open_world_hint=True,
        ),
    )
    async def check_acmg(
        spec_dir: str,
        offline: bool = False,
        sf_list: str | None = None,
    ) -> AcmgReportModel:
        """Check every authored `acmg_sf` against the ACMG secondary-findings list.

        Reports and never fills: `acmg_sf` is an authored cell this asks a registry
        about, so writing it from the list would make the check compare the list with
        itself and agree perfectly. What it writes is `verification.json` — the record
        that the question was put and over how many rows, never a value.

        **Read `unverifiable` before `mismatches`.** ACMG republishes, so a
        disagreement the list cannot settle may be the module being current against an
        archive that moved under it. A mismatch is a decision for a pilot, not a repair
        to apply.

        `sf_list` points at a built ACMG snapshot directory; omit it and a snapshot in
        `$JUST_DNA_ACMG_CACHE` (or the shared cache base) is used, falling back to
        scraping NCBI's page, which still serves v3.2. `provision_caches` builds the
        lane — it is one of the five nobody may publish, since the list is Elsevier
        supplementary material. `offline` needs `sf_list`, or nothing is checked and
        `skipped` says so.
        """
        target = resolve_dir(spec_dir, settings)
        if not (target / "variants.csv").exists():
            return AcmgReportModel(
                spec_dir=str(target),
                attested=False,
                attestation_note=NOT_APPLICABLE,
                skipped="no variants.csv, so no row states an acmg_sf to check",
            )

        eff_offline = offline_for(settings, offline)
        snapshot = resolve_dir(sf_list, settings) if sf_list else None
        try:
            report = await run_sync(
                lambda: verify_acmg_sf(
                    spec_dir=target,
                    mode="best_effort",
                    offline=eff_offline,
                    snapshot_dir=snapshot,
                )
            )
        except AcmgListUnavailable as exc:
            # The one failure here that is a SKIP: the check applies and did not run,
            # so upstream's own skip record is written rather than silence. An empty
            # report with no record reads exactly like a clean one.
            attested, note = _attest(
                [acmg_skipped("acmg_secondary_findings", exc.skip, detail=str(exc), source="acmg")],
                target,
            )
            return AcmgReportModel(
                spec_dir=str(target),
                attested=attested,
                attestation_note=note,
                skipped=str(exc),
                next_step=(
                    "No list was obtained, so nothing was compared — this is not a pass. "
                    "`provision_caches` builds the `acmg` lane from the workbook that "
                    "ships with just-dna-format, or pass `sf_list` to a built snapshot."
                ),
            )
        except AcmgSfError as exc:
            # Nothing attested: a module whose rows will not load has no bytes for an
            # attestation to bind to. Upstream's sentence is the answer.
            raise ToolError(f"the ACMG check could not run: {exc}") from exc

        attested, note = _attest([acmg_record(report)], target)
        mismatches = _by_gene(report.mismatches)
        unverifiable = _by_gene(report.unverifiable)
        notes = _by_gene(report.notes)
        # `AcmgReport.clean` is a `Verdict` since enricher 0.7.1 (our `S100`): falsy when
        # it carries a code, and `offline` is a code, so a run that read no list is a
        # `no` upstream — a gate has to pick an exit status. This is not a gate, so the
        # house tri-state holds here: no list read is `null`, never `false`, and
        # `not_consulted` is upstream's own word for which arm that was.
        read_a_list = report.not_consulted != "offline"
        return AcmgReportModel(
            spec_dir=str(target),
            version=report.version,
            checked=report.checked if read_a_list else None,
            clean=bool(report.clean) if read_a_list else None,
            skipped=(
                None
                if read_a_list
                else (
                    "no ACMG secondary-findings list was obtained, so every row is "
                    "unchecked and nothing was compared — not a pass. `provision_caches` "
                    "builds the `acmg` lane, or pass `sf_list` to a built snapshot."
                )
            ),
            mismatches=mismatches,
            unverifiable=unverifiable,
            stated=_acmg_stated(report) if read_a_list else None,
            notes=notes,
            warnings=list(report.warnings),
            attested=attested,
            attestation_note=note,
            next_step=_acmg_next_step(report, mismatches, unverifiable, notes),
        )

    # ----------------------------------------------------------------------- #
    # Repeat bands
    # ----------------------------------------------------------------------- #
    # Wrapped 0.35.0, and the pairing is why it is a bug rather than a gap: we ship
    # `draft_from_strchive` to WRITE `repeat_alleles.csv` and shipped nothing to check
    # one. A drafter with no checker is the surface teaching a step it cannot finish.
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Check repeat bands against STRchive",
            read_only_hint=False,
            idempotent_hint=True,
            open_world_hint=False,  # reads a provisioned snapshot; no request of its own
        ),
    )
    async def check_repeat_bands(spec_dir: str, catalogue: str | None = None) -> RepeatBandReport:
        """Compare `repeat_alleles.csv`'s bands against STRchive's, and report what differs.

        **A difference never fails anything and is never applied.** Where a catalogue
        and an expert author draw a repeat threshold in different places, both are
        claims by an authority — so this reports and the compile does not care.

        **Read `compared` before `findings`.** It is the denominator: an empty findings
        list beside an empty `compared` means nothing was checked, which is a different
        answer from everything agreeing. `withheld` names groups the catalogue holds no
        band for, and `contested` the groups where the two disagree.

        The catalogue's `pathogenic_max` is reported as its own finding and never
        written: it is the longest allele the literature records, not a clinical
        ceiling, and a module importing it would silently answer nothing for a longer
        one. `catalogue` points at a built STRchive snapshot or a `STRchive-loci.json`;
        omit it and the provisioned lane is used — `provision_caches` builds it, MIT.
        """
        target = resolve_dir(spec_dir, settings)
        if not (target / REPEAT_ALLELES_CSV).exists():
            return RepeatBandReport(
                spec_dir=str(target),
                attested=False,
                attestation_note=(
                    f"no {REPEAT_ALLELES_CSV} — the check does not apply, which is not a "
                    "skip, so no verification.json was created"
                ),
                next_step=(
                    f"This module authors no {REPEAT_ALLELES_CSV}. `draft_from_strchive` "
                    "writes one from the same catalogue this would check it against."
                ),
            )

        source = resolve_source(catalogue, settings) if catalogue else None
        try:
            # `write=True` is upstream's own attestation, written where the check ran.
            result = await run_sync(
                lambda: check_repeat_bands_(target, catalogue=source, mode="best_effort")
            )
        except StrchiveError as exc:
            raise ToolError(
                f"the repeat-band check could not run: {exc}. A missing catalogue is the "
                "usual cause — `provision_caches` builds the `strchive` lane, or pass "
                "`catalogue` to a built snapshot."
            ) from exc

        # `format_group_key` is upstream's, not `str(tuple)`: its docstring says the
        # rendered string is an API — `compile_module` copies these warnings into
        # `manifest.compilation.warnings` and a catalog reindexing has nothing else — so
        # rendering a key our own way would put a second spelling into somebody's report.
        # `str(finding)` is the whole sentence for the same reason.
        findings = [
            BandDifference(
                kind=f.kind,
                group_key=format_group_key(f.group_key),
                locus_id=f.locus_id,
                value=None if f.value is None else str(f.value),
                source_value=None if f.source_value is None else str(f.source_value),
                detail=str(f),
            )
            for f in result.findings
        ]
        return RepeatBandReport(
            spec_dir=str(target),
            compared=[format_group_key(g) for g in result.compared],
            withheld=[f"{format_group_key(key)}: {why}" for key, why in result.withheld],
            contested=["/".join(str(part) for part in key) for key in result.contested],
            findings=findings,
            warnings=list(result.warnings),
            mode=result.mode,
            dataset=result.dataset,
            attested=True,
            next_step=(
                f"{len(findings)} band difference(s) over {len(result.compared)} group(s) "
                "compared. Neither side is authoritative and nothing here fails a compile: "
                "a band you set deliberately stays. Change one only on evidence that "
                "outranks the catalogue, and `record_override` is what keeps the reason."
                if findings
                else f"{len(result.compared)} group(s) compared and no band differs."
                if result.compared
                else "Nothing was compared — read `withheld` and `warnings`. An empty "
                "findings list here is not agreement."
            ),
        )

    # ----------------------------------------------------------------------- #
    # LitVar coverage
    # ----------------------------------------------------------------------- #
    # F234: upstream asks by rsID, and since 0.12 (RM556) asks a coordinate row by the rsID
    # its matching placement in `resolution.csv` gives; a coordinate with none is in no count
    # it returns. `litcov.unasked_loci` lists those with the tables naming them.
    # Wrapped 0.35.0; new in enricher 0.7 and unwrapped until now.
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Which papers a variant-literature index holds per locus",
            read_only_hint=False,
            idempotent_hint=True,
            open_world_hint=True,
        ),
    )
    async def check_literature_coverage(
        spec_dir: str,
        offline: bool = False,
        detail: bool = False,
    ) -> LiteratureCoverageReportModel:
        """Report LitVar's literature coverage per locus, naming the tier that answered.

        **It answers *which papers discuss an allele that is already identified*. It
        does not answer *which allele a name meant*** — those read as the same question
        and are not. Measured upstream against two of the hardest records available
        (CIViC 1955 and 2131, four candidate alleles with registered CAIDs), the index
        returns no node for any of them: PubTator3 mines titles and abstracts, and
        those alleles live in a table inside a paywalled paper. Do not reach for this
        to recover an identity — `lookup_allele_identity` is that tool.

        Writes no row and no `sources.csv` entry, so the module does not *use* this
        source; what it writes is the attestation that the question was put. **Read
        `answered` as the denominator**: `total_loci - answered` were never established
        either way, and an `offline` run answers none of them, so a coverage number
        from one measures nothing. `total_loci` counts the rsIDs asked, a coordinate
        row's included when `resolution.csv` places it; one it does not place is never
        asked and is listed in `not_asked`, and a table not read is in `tables_not_read`.

        `position_only_residue` is the number worth reading — papers on a position node
        and on no allele node, meaning the index knows the site and not the allele.
        `detail=true` returns the per-locus rows; the summary holds otherwise.
        """
        target = resolve_dir(spec_dir, settings)
        eff_offline = offline_for(settings, offline)
        try:
            report = await run_sync(lambda: check_literature_coverage_(target, offline=eff_offline))
        except (ValueError, LitvarError) as exc:
            raise ToolError(f"the literature-coverage check could not run: {exc}") from exc

        attested, note = _attest(list(litvar_records(report)), target)
        asked = {locus.rsid for locus in report.loci if locus.rsid}
        not_asked = await run_sync(
            lambda: litcov.unasked_loci(target, list(report.tables_read), asked)
        )
        tiers: dict[str, int] = {}
        for locus in report.loci:
            tiers[locus.tier or "unchecked"] = tiers.get(locus.tier or "unchecked", 0) + 1
        answered = len(report.answered)
        return LiteratureCoverageReportModel(
            spec_dir=str(target),
            total_loci=len(report.loci),
            answered=answered,
            offline=report.offline,
            tiers=dict(sorted(tiers.items())),
            position_only_residue=report.position_only_residue,
            degraded=[str(locus.rsid) for locus in report.degraded if locus.rsid],
            tables_read=list(report.tables_read),
            tables_not_read=dict(report.tables_not_read),
            not_asked=[
                UnaskedLocusRow(
                    locus=locus.locus, tables=locus.tables, resolved_rsids=locus.resolved_rsids
                )
                for locus in not_asked
            ],
            loci=(
                [
                    LocusCoverageRow(
                        rsid=locus.rsid,
                        tier=locus.tier,
                        asked_tier=locus.asked_tier,
                        reason=locus.reason,
                        allele_pmids=locus.allele_pmids,
                        position_pmids=locus.position_pmids,
                        position_only_pmids=locus.position_only_pmids,
                        node_id=locus.node_id,
                    )
                    for locus in report.loci
                ]
                if detail
                else []
            ),
            attested=attested,
            attestation_note=note,
            next_step=(
                (
                    "Every locus is `unchecked` because the run was offline — that is not "
                    "coverage of zero, it is no measurement. Re-run with the ceiling clear."
                    if report.offline
                    else f"{answered} of the {len(report.loci)} rsIDs asked were answered. "
                    "PMIDs found here are candidates: take each one through `lookup_citation` "
                    "before it reaches a row, because existence never settles identity."
                )
                + _coverage_gaps(not_asked, dict(report.tables_not_read))
            ),
        )

    # ----------------------------------------------------------------------- #
    # PGx: allele function against PharmVar and CPIC
    # ----------------------------------------------------------------------- #
    # Wrapped 0.36.0 (F101). `module-check` taught `just-dna-enricher pgx` as a bare CLI
    # line beside four tools, and eleven of a thirteen-module PGx run had no in-surface
    # way to run the one check that reads `function_status` back against an authority.
    # `mode` is deliberately not exposed: upstream stores it and never reads it, so a
    # `strict` here would advertise a gate that does not exist (the guide's ROADWORKS).
    # Upstream attests itself, so `_attest` is not called — see `_recorded`.
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Check allele functions against PharmVar and CPIC",
            read_only_hint=False,  # licensing.csv rows and verification.json, never a cell
            idempotent_hint=True,
            open_world_hint=True,
        ),
    )
    async def check_pgx(
        spec_dir: str,
        use: str,
        offline: bool = False,
        pharmvar: bool = True,
        cpic: bool = True,
    ) -> PgxCheckReport:
        """Compare every authored `function_status` with PharmVar's and CPIC's, and report.

        **Reads `allele_function.csv` and `haplotypes.csv`, and never opens
        `diplotypes.csv`** — a green run says nothing about a diplotype's phenotype.
        A difference is reported and never applied. **The two legs are one opinion, not
        two**: PharmVar shows CPIC's own function for each allele, so they differ only
        when one snapshot is older, and PharmVar agreeing with a CPIC-drafted module
        confirms the names, not the functions. On the CPIC leg such a module meets its
        own source, which upstream names (`tautology`). Read `compared` as the
        denominator; `next_step` says what fell outside it: an allele a source names
        with no function is not compared, which is no disagreement.

        **`use` is required**: CPIC's curation is CC0 (0.15), PharmVar's terms bar sale,
        so `unstated` runs CPIC and skips PharmVar (unless `licensing.csv` declares a use
        for PharmVar, which then decides), and `commercial` is refused unless
        `pharmvar=false` runs the CPIC leg alone (refused too on a module whose licence
        table records no-sale CPIC terms). Each leg reads a built snapshot first and
        goes live only when there is none and the ceiling is clear; PharmVar live needs
        `PHARMVAR_API_KEY`. `offline` with no snapshot is a skip with a reason in
        `skipped_offline`, never a pass. Writes a `licensing.csv` row per source
        consulted and the `allele_function` record in `verification.json`.
        """
        declared = normalize_declared_use(use)
        target = resolve_dir(spec_dir, settings)
        eff_offline = offline_for(settings, offline)
        try:
            result = await run_sync(
                lambda: enrich_pgx(
                    target,
                    mode="best_effort",
                    offline=eff_offline,
                    declared_use=declared,
                    use_pharmvar=pharmvar,
                    use_cpic=cpic,
                    write=True,
                )
            )
        except (PgxEnrichmentError, LicenseRefusal) as exc:
            # Enricher 0.15 (RM721): the PharmVar leg still refuses a commercial use, and
            # upstream's refusal does not name the way round it. Named only where it works:
            # upstream refuses `commercial` before any leg runs when the licence table already
            # records a no-sale annotation row (CPIC's definitions among them), read here with
            # upstream's own predicate.
            no_sale = sorted(
                {row.source for row in read_sources_file(target) if taints_commercial_use(row)}
            )
            if declared != "commercial" or not cpic:
                around = ""
            elif no_sale:
                around = (
                    f" The licence table records no-sale terms for {', '.join(no_sale)}, so "
                    "no leg can run commercially on this module, `pharmvar=false` included."
                )
            elif pharmvar:
                around = " Pass `pharmvar=false` to run the CPIC leg alone: CPIC's curation is CC0."
            else:
                around = ""
            raise ToolError(
                f"the PGx allele-function check could not run: {exc}{around}"
            ) from exc

        # Upstream merges one value stated by both legs into one finding (RM580); `also`
        # carries the second leg, which a projection without it would drop.
        conflicts = [
            FunctionConflictRow(
                gene=c.gene,
                allele=c.allele,
                authored=c.authored,
                reported=c.reported,
                source=c.source,
                also=list(c.also),
            )
            for c in result.conflicts
        ]
        record = _record(target, "allele_function")
        stated = await run_sync(lambda: _functions_stated(target))
        compared_legs = _legs_that_compared(record, result.routes)
        copies = sorted(set(result.routes) - set(compared_legs))
        copy_note = (
            f" {', '.join(copies)} answered with a copy, not a comparison: this module's "
            "values were drafted from that same release (see `warnings`)."
            if copies
            else ""
        )
        # F228: a leg that compared after one edit counts the drafter's copies as agreeing.
        copy_note += "".join(
            _edited_draft_note(
                target,
                leg,
                next(
                    (r.dataset for r in result.rows if r.source == leg and r.layer == "annotation"),
                    None,
                ),
            )
            for leg in compared_legs
        )
        return PgxCheckReport(
            spec_dir=str(target),
            compared=result.compared,
            conflicts=conflicts,
            routes=dict(result.routes),
            skipped=list(result.skipped),
            skipped_offline=list(result.skipped_offline),
            warnings=list(result.warnings),
            licence_rows=len(result.rows),
            declared_use=result.declared_use,
            attested=record is not None,
            next_step=_pgx_next_step(
                compared=result.compared,
                stated=stated,
                conflicts=conflicts,
                legs=compared_legs,
            )
            + (copy_note if result.compared else ""),
        )

    # ----------------------------------------------------------------------- #
    # PGx: evidence levels against the ClinPGx snapshot
    # ----------------------------------------------------------------------- #
    # Wrapped 0.36.0 (F101), the pairing of `draft_from_clinpgx`: a drafter shipped
    # with no checker. Unlike the drafter, `snapshot` is optional here because upstream
    # resolves the cache and, when the ceiling is clear, provisions one — the download
    # is gated on `offline` exactly as `enrich_module`'s is.
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Check pharm_variants.csv against the ClinPGx snapshot",
            read_only_hint=False,
            idempotent_hint=True,
            open_world_hint=True,
        ),
    )
    async def check_clinpgx(
        spec_dir: str,
        use: str,
        snapshot: str | None = None,
        offline: bool = False,
    ) -> ClinPgxCheckReport:
        """Compare every authored `evidence_level` in `pharm_variants.csv` with ClinPGx's.

        Reports and never fills. **Read `not_checked` before `conflicts`**: it is null
        only when the comparison ran, and an empty conflicts list with it set means
        nothing was compared — no table, no snapshot, a `use` that forbids it, or a
        module drafted from this very release whose values are still the drafter's.
        `unmatched` rows are unverified, not wrong.

        **`use` is required**; ClinPGx carries a no-sale clause. `snapshot` points at a
        built directory; omit it and the resolved cache is used, or one is provisioned
        from HuggingFace unless `offline` forbids it — there is no live ClinPGx API and
        there will not be one. Writes the `pgx_evidence_level` record in
        `verification.json`; a module with no `pharm_variants.csv` gets no record.
        """
        declared = normalize_declared_use(use)
        target = resolve_dir(spec_dir, settings)
        eff_offline = offline_for(settings, offline)
        reference = resolve_dir(snapshot, settings) if snapshot else None
        try:
            result = await run_sync(
                lambda: enrich_clinpgx(
                    target,
                    mode="best_effort",
                    declared_use=declared,
                    snapshot=reference,
                    offline=eff_offline,
                    download=not eff_offline,
                    write=True,
                )
            )
        except (ClinPgxEnrichmentError, LicenseRefusal) as exc:
            raise ToolError(f"the ClinPGx evidence-level check could not run: {exc}") from exc

        conflicts = [
            EvidenceConflictRow(
                rsid=c.rsid,
                drug=c.drug,
                genotype=c.genotype,
                authored=c.authored,
                reported=c.reported,
            )
            for c in result.conflicts
        ]
        # F228: after one edit the comparison counts the drafter's copies as agreeing.
        copies = (
            _edited_draft_note(target, CLINPGX_TERMS.source, result.dataset)
            if result.not_checked is None
            else ""
        )
        return ClinPgxCheckReport(
            spec_dir=str(target),
            compared=result.compared,
            not_checked=result.not_checked,
            conflicts=conflicts,
            unmatched=list(result.unmatched),
            dataset=result.dataset,
            declared_use=result.declared_use,
            warnings=list(result.warnings),
            attested=_recorded(target, "pgx_evidence_level"),
            next_step=(
                f"{len(conflicts)} evidence level(s) differ from {result.dataset}. ClinPGx "
                "re-grades, so the archive may be the stale side: check both, and change a "
                "cell only on evidence that outranks it — `record_override` keeps the reason."
                + copies
                if conflicts
                else f"{result.compared} evidence level(s) compared against {result.dataset} "
                "and none differs." + copies
                if result.not_checked is None
                else f"Not compared: `{result.not_checked}` — read `warnings`. An empty "
                "conflicts list here is not agreement."
            ),
        )

    # RM175: `clinpgx check-labels` (registry 0.39's V19). Upstream attests on every path
    # past the applicability test, so `attested` is read back from disk, as for
    # `check_clinpgx`. The check reads a provisioned snapshot and nothing else.
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Check PGx claims against regulators' drug labels",
            read_only_hint=False,
            idempotent_hint=True,
            open_world_hint=False,  # reads a provisioned snapshot; no request of its own
        ),
    )
    async def check_drug_labels(
        spec_dir: str, use: str, snapshot: str | None = None
    ) -> DrugLabelReport:
        """Compare a PGx module's gene/allele/drug claims with regulators' drug labels.

        Reads `diplotypes.csv` and `pharm_variants.csv` against ClinPGx's drug-label
        snapshot (FDA, EMA, Health Canada, PMDA, Swissmedic), at two tiers: gene + drug
        and allele + drug. **Read `not_checked` and `compared` before `findings`**:
        a difference never fails a compile, and an empty `findings` beside an empty
        `compared` means nothing was compared. A blank testing level is unknown, never
        a negative.

        **`use` is required**: ClinPGx forbids sale, so `commercial` is refused, and
        `unstated` skips unless `licensing.csv` declares a use for ClinPGx, which then
        decides. `snapshot` points at a built label snapshot; omit it and the
        provisioned `drug_labels` lane is used. Writes the
        `regulator_label_agreement` record in `verification.json`, no authored cell
        and no `licensing.csv` row.
        """
        declared = normalize_declared_use(use)
        target = resolve_dir(spec_dir, settings)
        reference = resolve_source(snapshot, settings) if snapshot else None
        before = _record(target, LABEL_CHECK)
        try:
            result = await run_sync(
                lambda: check_drug_labels_(
                    target, snapshot=reference, mode="best_effort", declared_use=declared
                )
            )
        except LicenseRefusal as exc:
            raise ToolError(f"refused: {exc}") from exc
        except DrugLabelError as exc:
            raise ToolError(f"the drug-label check could not run: {exc}") from exc

        # Upstream returns before attesting when the module carries neither PGx table, so a
        # record on disk then is an older run's, never this call's (RM178's auditor; the impact
        # check's no-rows rule).
        has_table = any((target / name).is_file() for name in (DIPLOTYPES_CSV, PHARM_VARIANTS_CSV))
        record = _record(target, LABEL_CHECK) if has_table else None
        report = DrugLabelReport(
            spec_dir=str(target),
            not_checked=result.not_checked,
            compared=[str(subject) for subject in result.compared],
            tier_subjects=dict(result.tier_subjects),
            findings=[
                LabelDifferenceRow(kind=f.kind, subject=str(f.subject), tier=f.tier, detail=str(f))
                for f in result.findings
            ],
            verdicts=sorted(
                (
                    LabelVerdictRow(
                        subject=str(subject),
                        tier=subject.tier,
                        concordance=verdict.concordance,
                        position=verdict.position,
                        contested=verdict.contested,
                    )
                    for subject, verdict in result.verdicts.items()
                ),
                key=lambda row: (row.tier, row.subject),
            ),
            arm_summary=arm_summary(result) or None,
            concordance_arms=dict(result.concordance_arms),
            position_arms=dict(result.position_arms),
            withheld=[note for _subject, note in result.withheld],
            unnamed_alleles=[str(subject) for subject in result.unnamed_alleles],
            unstated_labels=sorted(result.unstated_labels),
            unknown_levels=list(result.unknown_levels),
            regulators=list(result.regulators),
            dataset=result.dataset,
            declared_use=result.declared_use,
            mode=result.mode,
            warnings=list(result.warnings),
            # RM178: a skip keeps an earlier record (upstream RM72), as for the impact check.
            recorded_at=record.get("checked_at") if record else None,
            record_unchanged=(record == before) if record else None,
            attested=record is not None,
        )
        report.next_step = _label_next_step(report)
        return report

    # RM175: `alphagenome check` (registry 0.39's V19). Upstream attests itself, so
    # `attested` and `skipped` are read back from disk. The Atlas client is built only for a
    # threshold run that is not offline and has a straddling variant (RM178: an offline probe
    # that writes nothing says which), on a gate a cancelled call stops (RM153); a failed
    # handshake passes `client=None`, so upstream records the skip in its own words.
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Check variants against AlphaGenome's impact scores",
            read_only_hint=False,
            idempotent_hint=True,
            open_world_hint=True,  # the threshold leg asks the AlphaGenome Atlas
        ),
    )
    async def check_variant_impact(
        spec_dir: str,
        threshold: float | None = None,
        snapshot: str | None = None,
        refinement_cap: int = DEFAULT_REFINEMENT_CAP,
        offline: bool = False,
        use: str = "unstated",
        ctx: Context | None = None,
    ) -> VariantImpactReport:
        """Read a module's variants against AlphaGenome's precomputed impact (AVI) scores.

        The local AVI snapshot decides most rows offline. With a PHRED `threshold`, only
        the variants whose score interval spans it are asked of the AlphaGenome Atlas:
        **up to `refinement_cap` requests** (upstream refuses above it, before any
        request), none without a threshold or offline, and none for a threshold that
        lies in no row's interval (`next_step` says so). Each variant with no answer
        keeps its reason in `unanswered`; none of them is a zero.

        `snapshot` points at a built AVI snapshot; omit it and the provisioned
        `alphagenome_avi` lane is used. Refining needs `ALPHAGENOME_API_KEY`. Reports and
        never repairs: writes the `variant_impact_agreement` record in
        `verification.json`, no authored cell.

        **`use` is the module's licence position for the Atlas** (`non_commercial` lets it be
        asked; `unstated`, the default, does not, unless `licensing.csv` declares one).
        Without it a straddling variant stays straddling, with the reason `not_permitted`.
        `commercial` is refused before any Atlas query.
        """
        declared = normalize_declared_use(use)
        target = resolve_dir(spec_dir, settings)
        reference = resolve_source(snapshot, settings) if snapshot else None
        eff_offline = offline_for(settings, offline)
        refine = threshold is not None and not eff_offline
        handshake: list[str] = []
        gate = StoppableGate(interval=ATLAS_INTERVAL)

        def _atlas() -> Any:
            # RM711: upstream calls this only once it has an allowed, bounded request to make
            # (a straddling row under a non-commercial declaration, online), so no handshake is
            # spent on a run that needs none (RM178's probe, now upstream's). The absence it
            # returns is the skip key the record keeps; a failed handshake is `unreachable` and,
            # like every skip, keeps an earlier record.
            if atlas_absence():
                return ClientAbsence(
                    skip="no_credential", detail="no usable `ALPHAGENOME_API_KEY` is set."
                )
            try:
                client = new_atlas_client(gate)
            except ExpressionUnavailable as exc:
                handshake.append(f"{exc}; refining fell back to no client.")
                return ClientAbsence(skip="unreachable", detail=f"{exc}.")
            if client is None:
                return ClientAbsence(
                    skip="no_client", detail="no Atlas client could be built on this machine."
                )
            return client

        def _run():
            return check_variant_impact_(
                target,
                reference=reference,
                client_factory=_atlas if refine else None,
                threshold=threshold,
                mode="best_effort",
                offline=eff_offline,
                write=True,
                refinement_cap=refinement_cap,
                declared_use=declared,
            )

        before = _record(target, IMPACT_CHECK)
        if ctx and refine:
            await narrate(ctx, f"Checking {target.name} against AlphaGenome (PHRED {threshold})")
        try:
            result = await until_stopped(gate, _run)
        except LicenseRefusal as exc:
            # Enricher RM668: a commercial use (declared, or read from licensing.csv) is refused
            # before any Atlas request. A statement about the fetch, not a failed check.
            raise ToolError(f"refused: {exc}") from exc
        except VariantImpactError as exc:
            raise ToolError(f"the variant-impact check could not run: {exc}") from exc

        reasons: dict[str, int] = {}
        for _label, why in result.unanswered:
            reasons[why] = reasons.get(why, 0) + 1
        # Upstream returns before attesting when variants.csv has no rows, so a record
        # on disk then is an older run's and is not this call's attestation.
        rows = await run_sync(lambda: load_module_variants(target))
        record = _record(target, IMPACT_CHECK) if rows else None
        report = VariantImpactReport(
            spec_dir=str(target),
            subjects=result.subjects,
            decided=list(result.decided),
            straddling=list(result.straddling),
            refined=list(result.refined),
            unanswered=[UnansweredVariant(variant=v, reason=why) for v, why in result.unanswered],
            unanswered_by_reason=dict(sorted(reasons.items())),
            findings=[
                ImpactFindingRow(
                    kind=f.kind, variant=f.variant, detail=f.detail, observed_ref=f.observed_ref
                )
                for f in result.findings
            ],
            threshold=result.threshold,
            dataset=result.dataset,
            mode=result.mode,
            # RM658: each scored allele's side of the threshold.
            sides=[dataclasses.asdict(side) for side in result.sides],
            skipped=record.get("skipped") if record else None,
            recorded_at=record.get("checked_at") if record else None,
            record_unchanged=(record == before) if record else None,
            warnings=handshake + list(result.warnings),
            attested=record is not None,
        )
        report.next_step = _impact_next_step(report)
        return report
