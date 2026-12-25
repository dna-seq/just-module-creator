"""The offline arithmetic a curation pass had to write by hand — `RM26`.

Two independent unattended runs curated eighteen real modules between them, and
**every real defect either found was found by writing Python over the CSVs** while
five tools answered *"will this build?"* in different words. `F60` and `F61` carry
the measurements. The offline gate is right to pass those modules and says so
itself — *strict means reproducible, not correct* — so this is not a broken check.
It is that the entry point to a curation pass told you nothing.

**Every signal here is computable offline from files the plugin already reads.**
That is the boundary as much as the enabling condition: anything needing a live
source is a *check* and belongs beside `check_identifiers`, not here.

Three properties are load-bearing.

* **It reports and never repairs.** Several of these have honest explanations, and
  a run that produced this shape retracted two of its own three findings. A
  disagreement is not a defect report.
* **The output is a decision list.** If a human must choose, it goes in
  `decisions`; if nothing must be chosen, it does not. An old module is out of
  date, not defective — never *broken*, never *invalid*.
* **A signal that could not be computed says so, in its own list.** Collapsing
  "nothing to decide" and "the file this reads is not here" is the exact shape
  `F61` documents: a question that could not be put, presented as nothing to
  answer.

**Column names are the one thing here that is not generated**, because the audit
asks a question of specific cells and no schema can say which cells a question is
about. Which *tables* carry each column is generated, from `draft.DRAFTABLE`, and
`tests/test_audit.py::test_every_column_the_audit_reads_is_a_live_field` fails if
a name stops resolving — the `keyed_on` pattern, and the reason it exists.
"""

from __future__ import annotations

import csv
from collections.abc import Iterable, Mapping, Sequence
from importlib.metadata import version
from pathlib import Path
from statistics import NormalDist
from typing import Any

import yaml
from just_dna_compiler import draft
from just_dna_compiler.compiler import authored_input_entries
from just_dna_compiler.hints import DERIVED_TABLE_MODELS
from just_dna_enricher.derivation_records import (
    needs_rederive,
    newest_rederive_release,
    rederive_reasons,
)
from just_dna_format.layout import SidecarCollision, resolve_sidecar, sidecar_key
from just_dna_format.verification import attestation_failure, module_binding, read_verification
from just_dna_format.vrs import normalize_chrom
from just_dna_registry.specfiles import FACT_CSVS, RESOLUTION_CSV, SOURCES_CSV

from just_module_creator import cli_map
from just_module_creator.models import AuditSignal, ColumnFill

SPEC_YAML = "module_spec.yaml"
VERIFICATION_JSON = "verification.json"
STUDIES = "studies.csv"
VARIANTS = "variants.csv"
DIPLOTYPES = "diplotypes.csv"

#: Every column this module reads by name. Not generated and it cannot be: a schema
#: says what columns exist, never which one a question is about. The guard is a test
#: that resolves each against the live models rather than a comment promising it was
#: checked once.
COLUMNS_READ = frozenset(
    {
        "weight",
        "conclusion",
        "clin_sig",
        "effect_size",
        "effect_measure",
        "p_value",
        "p_value_num",
        "direction",
        "state",
        "rsid",
        "chrom",
        "start",
        "variant_key",
        "ref",
        "gene",
        "haplotype_name",
        "haplotype_a",
        "haplotype_b",
    }
)

#: How many names a headline lists before it stops listing them.
_EXAMPLES = 5

#: `|effect_size|` counts as "this is the Z of its own p-value" within this much of
#: `-Φ⁻¹(p/2)`. Relative, with a floor, because Z runs from about 2 to about 40 and a
#: fixed window is either useless at the top or credulous at the bottom.
_Z_RELATIVE = 0.01
_Z_FLOOR = 0.01

#: One row whose effect size happens to equal the Z of its own p-value is a
#: coincidence. The measured case was 242 of them. Below this the module is left
#: alone: a decision list that reports coincidences stops being read.
_Z_MIN_ROWS = 2

#: Spellings of `effect_measure` that already say Z, so a match is the label agreeing
#: with the number rather than contradicting it. `effect_measure` is documented as an
#: open set, so this cannot be generated and is matched loosely on purpose.
_Z_MEASURES = frozenset({"z", "zscore", "z-score", "z_score", "z score", "z-statistic", "zstat"})

_NORMAL = NormalDist()


# --------------------------------------------------------------------------- #
# Reading, and saying which read failed
# --------------------------------------------------------------------------- #
def tables_with(column: str) -> tuple[str, ...]:
    """Every authored table whose model carries this column, from upstream's roster.

    Generated rather than listed: `pharm_variants.csv` grew a `conclusion` and
    `pgs.csv` did not, and a hand-kept answer to that is a hand-kept schema fact.
    """
    return tuple(sorted(n for n, m in draft.DRAFTABLE.items() if column in m.model_fields))


def read_rows(path: Path) -> list[dict[str, str | None]]:
    if not path.is_file():
        return []
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def read_spec(spec_dir: Path) -> tuple[Mapping[str, Any] | None, str | None]:
    """`module_spec.yaml` as a plain mapping, or the reason it could not be read.

    Parsed here, not through upstream's public `compiler.load_spec` (their answer to our
    `S74`, F67), on purpose: that loader validates and raises on anything wrong, and an
    audit's subject is the half-written or older spec, where it must still say what the
    file declares. So this reads the two or three top-level keys it needs and folds no
    defaults; anything requiring the validated shape belongs in `validate_module`, which
    has it. `tests/test_audit.py::test_the_audit_reads_a_spec_upstreams_loader_refuses`
    fails if the loader ever accepts such a spec.
    """
    path = spec_dir / SPEC_YAML
    if not path.is_file():
        return None, f"there is no {SPEC_YAML} here, so nothing declares anything about the module"
    try:
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        return None, f"{SPEC_YAML} did not parse as YAML ({exc.__class__.__name__}); validate first"
    if not isinstance(doc, Mapping):
        return None, f"{SPEC_YAML} is not a mapping, so it declares no blocks to read"
    return doc, None


def _filled(rows: Sequence[Mapping[str, str | None]], column: str) -> int:
    return sum(1 for row in rows if (row.get(column) or "").strip())


def _listed(names: Iterable[str]) -> str:
    ordered = sorted(set(names))
    head = ", ".join(ordered[:_EXAMPLES])
    return head + (f", and {len(ordered) - _EXAMPLES} more" if len(ordered) > _EXAMPLES else "")


def _decide(name: str, headline: str, detail: Sequence[str] = ()) -> AuditSignal:
    return AuditSignal(name=name, state="decide", headline=headline, detail=list(detail))


def _clear(name: str, headline: str) -> AuditSignal:
    return AuditSignal(name=name, state="clear", headline=headline)


def _blocked(name: str, why: str) -> AuditSignal:
    return AuditSignal(
        name=name,
        state="not_computed",
        headline="this signal could not be computed, which is not the same as nothing to decide",
        why_not=why,
    )


# --------------------------------------------------------------------------- #
# The signals
# --------------------------------------------------------------------------- #
def weight_scale(spec_dir: Path) -> AuditSignal:
    """`weight` is filled, or deliberately empty, and `weighting:` says which.

    **Both directions are the same defect and both were measured.** One run found
    modules carrying weights on every row with no `weighting:` block anywhere; the
    other found a 190-row module with an **empty** `weight` on every row, no
    `weighting:`, passing strict and compiling green with `weights_rows: 190`.
    Nothing distinguishes "this author deliberately authors none" from "this author
    forgot", and that distinction is the entire reason the block exists — `weight`
    is the one magnitude in the format with no unit beside it.
    """
    name = "weight_scale"
    doc, why = read_spec(spec_dir)
    if doc is None:
        return _blocked(name, why or "")
    carried = tables_with("weight")
    present = [t for t in carried if (spec_dir / t).is_file()]
    if not present:
        return _blocked(
            name,
            f"no table that can carry a weight is here (looked for {', '.join(carried)}), so "
            "there is no scale to declare",
        )
    weighting = doc.get("weighting")
    declared = isinstance(weighting, Mapping) and any(
        str(weighting.get(key) or "").strip() for key in ("scale", "method", "note")
    )
    loaded = {t: read_rows(spec_dir / t) for t in present}
    counts = {t: (_filled(rows, "weight"), len(rows)) for t, rows in loaded.items()}
    filled = sum(f for f, _ in counts.values())
    total = sum(r for _, r in counts.values())
    if declared:
        return _clear(name, "`weighting:` declares what this module's weight column means")
    if filled:
        return _decide(
            name,
            f"{filled} of {total} row(s) carry a weight and nothing says what the scale is",
            [f"{t}: {f} of {r} rows carry a weight" for t, (f, r) in sorted(counts.items())],
        )
    if total:
        return _decide(
            name,
            f"no weight is authored on any of {total} row(s), and nothing says whether that "
            "was deliberate",
            [
                "an empty column and a deliberately unweighted module are the same bytes; "
                "`weighting:` is where the difference is recorded",
            ],
        )
    return _blocked(name, "the weight-bearing table(s) here carry no rows")


def checks_that_never_ran(spec_dir: Path) -> AuditSignal:
    """Records in `verification.json` that did not actually compare anything.

    Three states read very differently and only one of them says so out loud: a
    record with `skipped` set announces itself, a record that ran over **zero
    subjects** looks exactly like a clean one, and a check with no record at all is
    invisible from here.

    **That third one is a limit and is stated rather than papered over.** There is
    no public roster of which checks a module should have, and inventing one would
    be a hardcoded schema fact of the worst kind — a list that goes stale the next
    time upstream adds a check. So this reports on the records that are present, and
    the absence of the whole file is its own decision.
    """
    name = "checks_that_never_ran"
    path = spec_dir / VERIFICATION_JSON
    if not path.is_file():
        return _decide(
            name,
            "no check has ever been recorded against this module",
            [
                f"there is no {VERIFICATION_JSON}, so nothing here attests that any identifier, "
                "coordinate or reference-base comparison was ever put. A consumer holding the "
                "artifact cannot tell 'asked and clean' from 'never asked'.",
            ],
        )
    try:
        doc = read_verification(path)
    except (ValueError, OSError) as exc:
        return _blocked(name, f"{VERIFICATION_JSON} could not be read: {exc}")
    # F138: the compiler drops an attestation that no longer binds these bytes, so its
    # records describe a module that is not here. Read the same way the compiler reads
    # it (upstream's public binding over the authored inputs, and its own reason), and
    # report the signal not computed rather than decide on another module's records.
    stale = attestation_failure(doc, module_binding(authored_input_entries(spec_dir)))
    if stale is not None:
        return _blocked(
            name,
            f"{VERIFICATION_JSON} does not describe these bytes, so its records say nothing "
            f"about this module: {stale}",
        )
    records = list(doc.records)
    if not records:
        return _decide(name, f"{VERIFICATION_JSON} carries no records at all")
    skipped = [r for r in records if r.skipped]
    empty = [r for r in records if not r.skipped and not r.subjects]
    if not skipped and not empty:
        return _clear(
            name,
            f"every one of {len(records)} recorded check ran over at least one subject",
        )
    # The silent ones first, and the ordering is the point: a record carrying
    # `skipped` announces itself and a reader can dismiss it in a glance, while
    # `subjects: 0` with no reason is indistinguishable from a clean pass. Both are
    # not-a-pass; only one of them says so.
    detail = [
        f"{r.check}: ran over 0 subjects and gives no reason, so it reads exactly like a clean "
        "check and established nothing"
        for r in sorted(empty, key=lambda r: r.check)
    ]
    # Upstream's own reason string, verbatim. Never matched against a list of ours:
    # the skip vocabulary is theirs and a copy of it here would go stale the next
    # time they add one — the reader routes on the word, which is why it is quoted
    # rather than classified.
    detail += [
        f"{r.check}: did not run — {r.skipped}"
        + (f" ({r.detail})" if (r.detail or "").strip() else "")
        for r in sorted(skipped, key=lambda r: r.check)
    ]
    # F223: a reason that names an enricher flag ("recorded rows are compared only under
    # --rederive") names the CLI's route, not this surface's. Which tool does it here is
    # `cli_map`'s, one line per flag or command named, so the route is not left to guess.
    detail += cli_map.for_messages(r.detail or "" for r in skipped)
    detail.append(
        "a check with no record at all is invisible here: there is no published roster of what "
        "should have run, so this reads the records present and nothing else."
    )
    stated = f", {len(skipped)} saying why" if skipped else ""
    silent = f"{len(empty)} of them silently" if empty else "none of them silently"
    return _decide(
        name,
        f"{len(skipped) + len(empty)} of {len(records)} recorded check(s) compared nothing — "
        f"{silent}{stated}",
        detail,
    )


def findings_without_detail(spec_dir: Path) -> AuditSignal:
    """A record that counted disagreements and kept none of them.

    Measured at 52 unresolved ClinVar disagreements across two modules, with
    `detail: null` and no sidecar naming the rows — so the module publishes the
    number and nobody can ever find out which rows it counted. **The retention is
    upstream's** and is filed as format-tree `S70`; the rollup is ours, because
    this is the surface somebody reads before deciding whether the module is done.
    """
    name = "findings_without_detail"
    path = spec_dir / VERIFICATION_JSON
    if not path.is_file():
        return _blocked(name, f"there is no {VERIFICATION_JSON} to read counts out of")
    try:
        doc = read_verification(path)
    except (ValueError, OSError) as exc:
        return _blocked(name, f"{VERIFICATION_JSON} could not be read: {exc}")
    mute = [r for r in doc.records if r.findings and not (r.detail or "").strip()]
    if not mute:
        counted = sum(r.findings for r in doc.records)
        return _clear(
            name,
            f"every recorded check that counted a finding also kept one ({counted} counted)",
        )
    return _decide(
        name,
        f"{sum(r.findings for r in mute)} recorded finding(s) across "
        f"{len(mute)} check(s) name no row",
        [
            f"{r.check}: {r.findings} finding(s), detail null"
            for r in sorted(mute, key=lambda r: r.check)
        ]
        + [
            "re-run the check that produced them and read its report, which does name rows; "
            "the record itself cannot be made to say more from here."
        ],
    )


def _z_for(p_value: float) -> float | None:
    """`-Φ⁻¹(p/2)`, the two-sided Z of a p-value. `None` outside (0, 1]."""
    if not 0 < p_value <= 1:
        return None
    return -_NORMAL.inv_cdf(p_value / 2)


def _p_of(row: Mapping[str, str | None]) -> float | None:
    for column in ("p_value_num", "p_value"):
        raw = (row.get(column) or "").strip()
        if raw:
            try:
                return float(raw)
            except ValueError:
                continue
    return None


def effect_size_is_its_own_z(spec_dir: Path) -> AuditSignal:
    """`effect_size` labelled as something it is not, caught by arithmetic.

    A "beta" of 7.29 on an item-level irritability score is not a possible effect
    size; it is the Z-statistic for that row's own p-value, to three decimals. One
    module then held Z-statistics beside genuine per-allele betas of order 0.02
    under one unit label, which makes every downstream comparison of that column
    meaningless. Measured at 242 variants across four published modules.

    Two authored columns and a normal quantile — nothing external, which is what
    makes it belong here rather than in a check.
    """
    name = "effect_size_is_its_own_z"
    path = spec_dir / STUDIES
    rows = read_rows(path)
    if not rows:
        return _blocked(
            name,
            f"no {STUDIES} with rows: the p-value and the effect size have to sit on one row for "
            "this arithmetic, and that table is where they do",
        )
    comparable = 0
    matched: list[tuple[str, str, float, float]] = []
    for row in rows:
        p_value, raw = _p_of(row), (row.get("effect_size") or "").strip()
        if p_value is None or not raw:
            continue
        try:
            size = abs(float(raw))
        except ValueError:
            continue
        z_value = _z_for(p_value)
        if z_value is None:
            continue
        comparable += 1
        measure = (row.get("effect_measure") or "").strip()
        if measure.lower() in _Z_MEASURES:
            continue
        if abs(size - z_value) <= max(_Z_RELATIVE * z_value, _Z_FLOOR):
            matched.append(((row.get("rsid") or "?").strip(), measure or "(blank)", size, z_value))
    if not comparable:
        return _blocked(
            name,
            f"no row in {STUDIES} carries both a usable p-value and an effect size",
        )
    if len(matched) < _Z_MIN_ROWS:
        return _clear(
            name,
            f"no effect size in {comparable} comparable row(s) is the Z of its own p-value"
            + (
                f" ({len(matched)} single row does, which is a coincidence at this scale)"
                if matched
                else ""
            ),
        )
    return _decide(
        name,
        f"{len(matched)} of {comparable} comparable row(s) carry an effect size equal to the Z "
        "of that row's own p-value, under a label that says otherwise",
        [
            f"{rsid}: {size:.4g} labelled {measure}, Z of its p-value is {z:.4g}"
            for rsid, measure, size, z in matched[:_EXAMPLES]
        ]
        + ([f"and {len(matched) - _EXAMPLES} more row(s)"] if len(matched) > _EXAMPLES else [])
        + [
            "if these are Z-statistics, `effect_measure` should say so — and check whether the "
            "same column also holds genuine effect sizes under that one label, which is what "
            "makes the column uncomparable rather than merely mislabelled."
        ],
    )


def clinical_claims_without_studies(spec_dir: Path) -> AuditSignal:
    """Rows asserting clinical significance with no paper anywhere behind them.

    The rule existed in `module-status` and was scoped to `variants.csv`, so a
    1,482-row PGx module fell outside it and nothing fired — which is §8's first
    prose trap exactly: a check is only as wide as the table it reads. Which tables
    can carry a clinical call is generated here, so a new one is in scope the day
    upstream adds it.
    """
    name = "clinical_claims_without_studies"
    bearing = tables_with("clin_sig")
    counts = {
        table: _filled(read_rows(spec_dir / table), "clin_sig")
        for table in bearing
        if (spec_dir / table).is_file()
    }
    claimed = {table: n for table, n in counts.items() if n}
    if not counts:
        return _blocked(
            name,
            f"none of the tables that can carry a clinical call are here ({', '.join(bearing)})",
        )
    if not claimed:
        return _clear(name, f"no row authors a clin_sig value ({_listed(bearing)} read)")
    if (spec_dir / STUDIES).is_file() and read_rows(spec_dir / STUDIES):
        return _clear(
            name,
            f"{sum(claimed.values())} clinical call(s) sit beside a {STUDIES} with rows — "
            "module-level, so this does not say each call's own variant is cited",
        )
    return _decide(
        name,
        f"{sum(claimed.values())} row(s) assert a clinical significance and no {STUDIES} carries "
        "a paper behind them",
        [f"{table}: {n} row(s) with clin_sig filled" for table, n in sorted(claimed.items())]
        + [
            "the module may be right and simply uncited, which is a decision to state rather "
            "than a defect to repair — but a reader has no way to check any of it."
        ],
    )


#: The `direction`/`state` values that assert a clinical lean. `unknown` and
#: `contested` are excluded deliberately: both are honest non-claims — one an
#: absence, one a recorded disagreement — and neither needs a paper behind it.
#: `neutral` is excluded for the same reason a zero weight is a claim but not a
#: lean: it asserts no direction to be wrong about.
_DIRECTIONAL = frozenset({"risk", "protective"})


def _variant_identities(rows: Sequence[Mapping[str, str | None]]) -> set[tuple[str, ...]]:
    """Every way a row names a variant, as identities another table can be joined on.

    Deliberately generous: a row contributes its rsID *and* its coordinate where it
    has both, so a study citing one spelling grounds a variant row written in the
    other. Over-matching here makes the signal quieter, which is the right way to be
    wrong — a false *clear* costs an author one uncited row they already know about,
    where a false *decide* on a grounded row teaches them to ignore the signal.

    A study row naming no variant at all (legal since 0.6 — it grounds a threshold or
    the module) contributes nothing here, and correctly so: it is not evidence about
    any particular variant.

    **Contigs are folded with the format's own `normalize_chrom`, never by hand.**
    A first cut spelled the fold as `lstrip("chrCHR")`, which turns `chrM` into `M`
    while `MT` stays `MT` — so `mt_common_deletion`, whose three studies cite the
    three positions its three variants are at, reported all three as uncited. That
    is the whole signal inverted by a contig spelling, and it is why the roster below
    was measured against the reference corpus before this shipped rather than after.
    """
    out: set[tuple[str, ...]] = set()
    for row in rows:
        rsid = (row.get("rsid") or "").strip().lower()
        if rsid:
            out.add(("rsid", rsid))
        chrom = normalize_chrom((row.get("chrom") or "").strip() or None)
        start = (row.get("start") or "").strip()
        if chrom and start:
            out.add(("pos", chrom, start))
    return out


def directional_claims_without_studies(spec_dir: Path) -> AuditSignal:
    """`variants.csv` rows that lean risk/protective with no study naming that variant.

    **This is `F98`, and it is the sibling signal's own scope trap.**
    `clinical_claims_without_studies` reads `clin_sig` and reports on "a clinical
    significance", so a module asserting `state=risk`, `direction=risk` and a non-zero
    `weight` with no paper anywhere came back **clear** — the six AlphaGenome-predicted
    rows of `apoe_locus_compound`, whose clinical role is assumed from a predicted
    expression effect. A consumer reports `state` and `direction`; it does not first
    check which column the claim arrived in.

    Two scoping choices, both stated rather than left to be discovered:

    * **Per variant in `variants.csv`; module-level in `diplotypes.csv`.** A diplotype
      row keys on a haplotype pair and `StudyRow` names no gene or haplotype, so no
      study row can be joined to one. Its leaning rows are read the way the sibling
      reads clinical calls (a `studies.csv` with rows clears them, said as
      module-level), and before F138 they were not read at all, so a diplotype module
      was always `not_computed`.
    * **Per variant, not per module.** The sibling clears as soon as `studies.csv` has
      any row at all, which passes a thousand-row module carrying one citation. This
      asks whether *this row's own variant* is named by some study, which is the
      question an author actually has to answer.
    """
    name = "directional_claims_without_studies"
    variants = _variant_leaning(spec_dir)
    table = spec_dir / DIPLOTYPES
    diplotypes = _leaning(read_rows(table)) if table.is_file() else []
    if not diplotypes:
        return variants
    cited = (spec_dir / STUDIES).is_file() and bool(read_rows(spec_dir / STUDIES))
    clause = (
        f"{len(diplotypes)} leaning {DIPLOTYPES} row(s) read module-level only (a haplotype pair "
        f"has no variant identity a {STUDIES} row can name), "
        + (f"beside a {STUDIES} with rows" if cited else f"with no {STUDIES} row behind them")
    )
    if variants.state == "not_computed" or (variants.state == "clear" and not cited):
        if cited:
            return _clear(name, clause)
        return _decide(
            name,
            clause,
            [
                "an uncited direction is a decision to state rather than a default to inherit: "
                "cite the guideline or paper in studies.csv, or say so in the rows' conclusion.",
                *([f"{VARIANTS}: {variants.why_not}"] if variants.why_not else []),
            ],
        )
    return variants.model_copy(update={"headline": f"{variants.headline}; {clause}"})


def _leaning(rows: Sequence[Mapping[str, str | None]]) -> list[Mapping[str, str | None]]:
    return [
        row
        for row in rows
        if (row.get("direction") or "").strip().lower() in _DIRECTIONAL
        or (row.get("state") or "").strip().lower() in _DIRECTIONAL
    ]


def _variant_leaning(spec_dir: Path) -> AuditSignal:
    """The per-variant half of `directional_claims_without_studies`, over `variants.csv`."""
    name = "directional_claims_without_studies"
    path = spec_dir / VARIANTS
    if not path.is_file():
        return _blocked(name, f"{VARIANTS} is not here, so no row could be read")
    rows = read_rows(path)
    if not rows:
        return _blocked(name, f"{VARIANTS} carries no rows")

    leaning = _leaning(rows)
    if not leaning:
        return _clear(name, f"no {VARIANTS} row leans risk or protective")

    # A symbolic allele spans an interval, and a study cites a point inside or beside
    # it — `cyp2d6_structural`'s CNV sits at 42126499 while its studies name 42126400,
    # 99 bp away and describing the same tandem repeat. Point-joining those reports a
    # cited row as uncited, so they are set aside and COUNTED rather than dropped: a
    # row this signal could not assess is not a row it cleared.
    symbolic = [r for r in leaning if "<" in f"{r.get('alts') or ''}{r.get('genotype') or ''}"]
    joinable = [r for r in leaning if r not in symbolic]
    if not joinable:
        return _blocked(
            name,
            f"all {len(leaning)} leaning row(s) carry a symbolic allele, which spans an "
            "interval no point join against a study coordinate can settle",
        )

    studies = read_rows(spec_dir / STUDIES) if (spec_dir / STUDIES).is_file() else []
    grounded = _variant_identities(studies)
    ungrounded = [row for row in joinable if not (_variant_identities([row]) & grounded)]
    if not ungrounded:
        return _clear(
            name,
            f"every one of {len(joinable)} joinable leaning row(s) has a {STUDIES} row naming "
            f"its variant"
            + (f"; {len(symbolic)} symbolic-allele row(s) not assessed" if symbolic else ""),
        )

    def _name(row: Mapping[str, str | None]) -> str:
        rsid = (row.get("rsid") or "").strip()
        pos = f"{(row.get('chrom') or '?').strip()}:{(row.get('start') or '?').strip()}"
        lean = (row.get("direction") or row.get("state") or "").strip()
        return f"{rsid or pos} {(row.get('genotype') or '').strip()} → {lean}"

    return _decide(
        name,
        f"{len(ungrounded)} of {len(joinable)} joinable {VARIANTS} row(s) lean risk or "
        f"protective with no {STUDIES} row naming that variant",
        [_name(row) for row in ungrounded[:_EXAMPLES]]
        + (
            [f"and {len(ungrounded) - _EXAMPLES} more row(s)"]
            if len(ungrounded) > _EXAMPLES
            else []
        )
        + [
            "an uncited direction is a legitimate thing to publish — a prediction, a "
            "mechanism argument, an author's own judgement — but it is a decision to "
            "state rather than a default to inherit, and nothing downstream can tell it "
            "apart from a cited one. Say so in the row's conclusion, or cite it.",
        ]
        + (
            [
                f"{len(symbolic)} further leaning row(s) carry a symbolic allele and were NOT "
                "assessed: they span an interval, and a study citing a point beside one is not a "
                "miss this signal can tell from a gap."
            ]
            if symbolic
            else []
        ),
    )


def column_fill(spec_dir: Path) -> list[ColumnFill]:
    """How full every column of every authored table is. Data, not a decision.

    The cheapest thing in this module and the one most asked for: it turns "what is
    there to curate" from a question into a table. Five of six curated modules had
    `category` empty on every row, reported as `categories: []` and read as
    unremarkable.

    Deliberately **not** a signal. Nobody has to decide anything about a fill count;
    a person reading one decides something, which is a different act and belongs to
    them.
    """
    out: list[ColumnFill] = []
    for table in sorted(draft.DRAFTABLE):
        path = spec_dir / table
        if not path.is_file():
            continue
        rows = read_rows(path)
        if not rows:
            continue
        columns = [c for c in rows[0] if c]
        for column in columns:
            out.append(
                ColumnFill(csv=table, column=column, rows=len(rows), filled=_filled(rows, column))
            )
    return out


#: Every signal, in the order a reader should meet them. A list rather than a
#: registry: adding one is adding a line here, and nothing dispatches by name.
#: The derived sidecars whose rows name a variant the authored tables should name too.
#: `expression_effects.csv` is left out on purpose: the Atlas pass answers for every
#: scored variant in the queried window, so its rows naming unauthored variants is the
#: point of the query, not a leftover. `sources.csv` is the authored licence table. The
#: rest is upstream's roster.
_VARIANT_SIDECARS = tuple(
    sorted((set(FACT_CSVS) | {RESOLUTION_CSV}) - {"expression_effects.csv", SOURCES_CSV})
)


def _authored_identities(spec_dir: Path) -> tuple[set[str], set[tuple[str, str]]]:
    """Every variant identity the authored tables name: rsIDs and keys, and places.

    The authored roster is upstream's (`draft.DRAFTABLE`). Every cell is taken, lowercased,
    so a key in any column counts; that over-matches, which errs toward silence.
    """
    values: set[str] = set()
    places: set[tuple[str, str]] = set()
    for name in sorted(draft.DRAFTABLE):
        path = spec_dir / name
        if not path.is_file():
            continue
        for row in read_rows(path):
            values.update((v or "").strip().lower() for v in row.values() if isinstance(v, str))
            chrom = normalize_chrom((row.get("chrom") or "").strip() or None)
            start = (row.get("start") or "").strip()
            if chrom and start:
                places.add((chrom, start))
    values.discard("")
    # An rsID-only authored row has its place only through resolution, and a coordinate-
    # keyed sidecar (frequencies) names it by that place: so a resolution row for an
    # authored variant lends the authored set its key and place. Measured on a corpus
    # module, where 235 frequency rows read as unauthored without it.
    try:
        resolution = resolve_sidecar(spec_dir, RESOLUTION_CSV)
    except SidecarCollision:
        resolution = None
    if resolution is not None and resolution.is_file():
        for row in read_rows(resolution):
            keys = {(row.get(c) or "").strip().lower() for c in ("variant_key", "rsid")} - {""}
            if keys & values:
                values.update(keys)
                chrom = normalize_chrom((row.get("chrom") or "").strip() or None)
                start = (row.get("start") or "").strip()
                if chrom and start:
                    places.add((chrom, start))
    return values, places


def unauthored(spec_dir: Path, rows: Sequence[Mapping[str, str | None]]) -> list[int]:
    """Indexes of the sidecar rows naming a variant no authored table names (F137, F138).

    A row's identities are its `variant_key`, its `rsid` and its `(chrom, start)`; any one
    found in any authored table counts as still named, and a row carrying none of them
    (a gene- or assertion-keyed row) is never reported, because nothing here could tell.
    """
    if not rows:
        return []
    values, places = _authored_identities(spec_dir)
    out: list[int] = []
    for index, row in enumerate(rows):
        ids = {(row.get(column) or "").strip().lower() for column in ("variant_key", "rsid")} - {""}
        chrom = normalize_chrom((row.get("chrom") or "").strip() or None)
        start = (row.get("start") or "").strip()
        place = (chrom, start) if chrom and start else None
        if not ids and place is None:
            continue
        if ids & values or (place is not None and place in places):
            continue
        out.append(index)
    return out


def sidecar_rows_nothing_authors(spec_dir: Path) -> AuditSignal:
    """Derived rows for a variant the author no longer names anywhere (F137).

    Sidecars merge rather than clobber, so a row the triage pass wrote for a variant
    later dropped (or a table later removed) stays, and a compile hashes it into
    `manifest.derived` and publishes the file. Upstream's compile warning for
    `resolution.csv` is their RM422; this is the offline signal, and the repair is
    `refresh_sidecar`, which captures before it deletes.
    """
    name = "sidecar_rows_nothing_authors"
    present: dict[str, Path] = {}
    for sidecar in _VARIANT_SIDECARS:
        try:
            path = resolve_sidecar(spec_dir, sidecar)
        except SidecarCollision as exc:
            return _blocked(name, str(exc))
        if path is not None and path.is_file():
            present[sidecar] = path
    if not present:
        return _clear(name, "no variant-keyed derived sidecar is here")
    if not any((spec_dir / table).is_file() for table in draft.DRAFTABLE):
        return _blocked(name, "no authored table is here to compare the sidecars against")
    found: dict[str, list[str]] = {}
    for sidecar, path in present.items():
        rows = read_rows(path)
        for index in unauthored(spec_dir, rows):
            row = rows[index]
            found.setdefault(sidecar, []).append(
                (row.get("rsid") or row.get("variant_key") or "").strip()
                or f"{(row.get('chrom') or '?').strip()}:{(row.get('start') or '?').strip()}"
            )
    if not found:
        return _clear(name, f"every variant in {_listed(present)} is named by an authored table")
    total = sum(len(v) for v in found.values())
    return _decide(
        name,
        f"{total} derived row(s) name a variant no authored table names",
        [f"{sidecar}: {_listed(names)}" for sidecar, names in sorted(found.items())]
        + [
            "a compile hashes these files into the manifest and a spec upload carries them. If "
            "you removed the variants, refresh_sidecar re-derives each file from what you author "
            "now, capturing the old one first; if you mean to keep them, author the variants.",
        ],
    )


HAPLOTYPES = "haplotypes.csv"

#: The scope line every answer of `haplotype_sites_without_ref` carries, because the signal
#: reads the sidecar and a second road to the same null `ref` does not pass through it.
_REF_SCOPE = (
    "read from resolution.csv and haplotypes.csv's own ref column. An indel authored at a "
    "start the resolution table spells differently can also compile with no ref, at the "
    "compiler's join, and that road is not read here (issue #9, upstream's to warn on)"
)


#: What `haplotype_sites_without_ref` says after its per-gene lines, whole; `enrich_module`
#: carries the per-gene lines and points here for these.
NO_REF_GUIDANCE = (
    "a haplotype carries ref at a site of its gene it does not list (the format's rule for "
    "haplotypes.csv), so with no ref there a consumer's caller can place none of them: their "
    "diplotypes are never reached, and only genomes matching a placeable pair get an answer. "
    "The strict compile stays green over it (compiler 0.11).",
    "the choice is the author's. The fill upstream recommends (compiler S221): author ref at "
    "EVERY site of the gene, not only these, from the reference allele's own row in the "
    "defining source (CPIC's *1), since their phase-ambiguity check reads only an authored ref. "
    "Or drop a site nothing needs. Log the edit (record_override). A ref copied from the "
    "sequence the reference-allele check reads makes that check agree with itself, and a site "
    "no source records stays unfilled by design: nothing here guesses a base.",
    f"scope: {_REF_SCOPE}.",
)


def _site_key(row: Mapping[str, str | None]) -> str | None:
    """A haplotype site as `resolution.csv` keys it: the rsID, else `chrom:start`."""
    rsid = (row.get("rsid") or "").strip().lower()
    if rsid:
        return rsid
    chrom = normalize_chrom((row.get("chrom") or "").strip() or None)
    start = (row.get("start") or "").strip()
    return f"{chrom}:{start}" if chrom and start else None


def _priced_sites(rows: Sequence[Mapping[str, str | None]]) -> dict[str, bool]:
    """Each resolution key, and whether any of its loci carries a reference base.

    A row is keyed by its `variant_key` (the authored identity: an rsID, or `chrom:start` for
    a site authored by coordinate, which keeps that key after resolution finds it an rsID)
    and by its rsID. Never by its resolved place: an indel's resolved start is the
    left-aligned one, and keying it by place would match a site it is not.
    """
    priced: dict[str, bool] = {}
    for row in rows:
        has_ref = bool((row.get("ref") or "").strip())
        key = (row.get("variant_key") or "").strip().lower()
        if ":" in key:
            chrom, _, start = key.partition(":")
            key = _site_key({"chrom": chrom, "start": start}) or ""
        rsid = (row.get("rsid") or "").strip().lower()
        keys = {k for k in (key, rsid) if k}
        for k in keys:
            priced[k] = priced.get(k, False) or has_ref
    return priced


def haplotype_sites_without_ref(spec_dir: Path) -> AuditSignal:
    """Haplotype sites that carry no reference base, and what they leave unplaceable (RM155).

    A haplotype carries `ref` at any site of its gene it does not list (the format's rule,
    TABLES.md § haplotypes.csv, upstream S118). With no `ref` at a site, that reading has
    nothing to fall back on: every haplotype not listing the site cannot be placed, and every
    diplotype naming one is unreachable, while enrich says `unresolved: []` and the strict
    compile is green (issue #9: 1 of 2,850 CYP2C9 pairs reachable). The empty `ref` is
    already in `resolution.csv`, so naming it is a join over what the sidecar carries.
    """
    name = "haplotype_sites_without_ref"
    hap_path = spec_dir / HAPLOTYPES
    if not hap_path.is_file():
        return _clear(name, f"there is no {HAPLOTYPES} here, so no haplotype site to read")
    try:
        resolution = resolve_sidecar(spec_dir, RESOLUTION_CSV)
    except SidecarCollision as exc:
        return _blocked(name, str(exc))
    if resolution is None or not resolution.is_file():
        return _blocked(
            name,
            f"there is no {RESOLUTION_CSV} yet, so no site's reference base is known: run "
            "enrich_module first. Until it runs, every site the haplotypes do not author a ref "
            "for compiles with none",
        )
    haplotypes = read_rows(hap_path)
    priced = _priced_sites(read_rows(resolution))

    # Per gene: the sites, which haplotype lists each, and which sites carry a ref somewhere.
    listed: dict[str, dict[str, set[str]]] = {}
    authored_ref: set[tuple[str, str]] = set()
    for row in haplotypes:
        gene = (row.get("gene") or "").strip()
        haplotype = (row.get("haplotype_name") or "").strip()
        key = _site_key(row)
        if not gene or not haplotype or key is None:
            continue
        listed.setdefault(gene, {}).setdefault(haplotype, set()).add(key)
        if (row.get("ref") or "").strip():
            authored_ref.add((gene, key))

    pairs: dict[str, set[tuple[str, str]]] = {}
    for row in read_rows(spec_dir / DIPLOTYPES):
        gene = (row.get("gene") or "").strip()
        a = (row.get("haplotype_a") or "").strip()
        b = (row.get("haplotype_b") or "").strip()
        if gene and a and b:
            pairs.setdefault(gene, set()).add((a, b))

    detail: list[str] = []
    totals = [0, 0, 0]  # sites, haplotypes left unplaceable, pairs naming one
    for gene in sorted(listed):
        by_haplotype = listed[gene]
        sites = set().union(*by_haplotype.values())
        unpriced = {s for s in sites if (gene, s) not in authored_ref and s not in priced}
        empty = {
            s for s in sites if (gene, s) not in authored_ref and s in priced and not priced[s]
        }
        missing = unpriced | empty
        if not missing:
            continue
        stuck = {h for h, own in by_haplotype.items() if not missing <= own}
        gene_pairs = pairs.get(gene, set())
        reached = {p for p in gene_pairs if p[0] in stuck or p[1] in stuck}
        totals[0] += len(missing)
        totals[1] += len(stuck)
        totals[2] += len(reached)
        line = f"{gene}: {len(missing)} of {len(sites)} site(s) carry no ref"
        if empty:
            line += (
                f" ({len(empty)} recorded in {RESOLUTION_CSV} with an empty ref: {_listed(empty)})"
            )
        if unpriced:
            line += f" ({len(unpriced)} with no {RESOLUTION_CSV} row at all: {_listed(unpriced)})"
        line += (
            f"; {len(stuck)} of {len(by_haplotype)} defined haplotype(s) do not list every one of "
            f"them and cannot be placed ({_listed(stuck)})"
        )
        if gene_pairs:
            line += f"; {len(reached)} of {len(gene_pairs)} distinct diplotype pair(s) name one"
        detail.append(line)

    if not detail:
        return _clear(name, f"every haplotype site carries a reference base ({_REF_SCOPE})")
    return _decide(
        name,
        f"{totals[0]} haplotype site(s) carry no reference base, so {totals[1]} haplotype(s) "
        f"cannot be placed and {totals[2]} diplotype pair(s) name one",
        detail + list(NO_REF_GUIDANCE),
    )


def _derived_present(spec_dir: Path) -> dict[str, Path]:
    """Every derived table on disk, one entry per table whatever its spelling."""
    present: dict[str, Path] = {}
    for name in sorted(DERIVED_TABLE_MODELS):
        key = sidecar_key(name)
        if key in present:
            continue
        path = resolve_sidecar(spec_dir, name)
        if path is not None and path.is_file():
            present[key] = path
    return present


#: `refresh_sidecar` cannot re-derive the licence table: each pass writes its own rows into it.
_SOURCES_NOTE = (
    "{file} is written a row at a time by the pass beside each table and refresh_sidecar "
    "cannot re-derive it: re-run the pass that owns the rows the change names (its items)."
)


def derivations_changed_since(spec_dir: Path, enriched_with: str | None) -> AuditSignal:
    """Derived tables whose derivation an enricher release after `enriched_with` declares changed.

    Upstream's offline record (`derivation_records`, RM399/RM441) answers per table and three
    ways. Nothing in a module says which enricher wrote a table (S164: `producer` is rewritten by
    a gap-fill while older rows stay), so the release comes from whoever ran the enrich and is
    never inferred here; without it this signal names each table's newest declared change.
    """
    name = "derivations_changed_since"
    try:
        present = _derived_present(spec_dir)
    except SidecarCollision as exc:
        return _blocked(name, str(exc))
    if not present:
        return _clear(name, "no derived table is here")
    installed = version("just-dna-enricher")
    # Upstream's records are keyed by the canonical name (`sidecar_key`: `sources.csv`); the
    # author reads the file they have, `licensing.csv` where that is the spelling on disk (F187).
    shown = {table: path.name for table, path in present.items()}
    if enriched_with is None:
        # F208: upstream's newest release counts one with no derivation record as one that
        # could have changed the table, so "last changed by" overstated what it says.
        newest = [
            f"{shown[table]}: newest enricher release that changed it or has no record to say "
            f"otherwise, {newest_rederive_release(table) or 'none'}"
            for table in present
        ]
        return _blocked(
            name,
            (
                "no table records the enricher release that wrote it (upstream S164; a stamp is "
                "RM441's to decide). Pass `enriched_with`, the enricher release the module was "
                f"last enriched with, to compare against the installed {installed}. Meanwhile, a "
                "table derived before the release named beside it is the one a re-derive can move: "
                + "; ".join(newest)
            ),
        )
    moved: list[str] = []
    tables: set[str] = set()
    unknown: dict[str, tuple[str, ...]] = {}
    for table in present:
        answer = needs_rederive(enriched_with, installed, table)
        reasons = rederive_reasons(enriched_with, installed, table)
        # F208: a release with no record stays reported beside a known change. The verdict
        # is already `decide` then (Kleene), but the unrecorded release may have moved the
        # table too, and dropping it hid that. Upstream's `needs_rederive` is `None` exactly
        # when there are unknown releases and no change, so this also covers every `None`.
        if reasons.unknown_releases:
            unknown[table] = reasons.unknown_releases
        if answer:
            tables.add(table)
            for release, change in reasons.changes:
                lane = f" ({change.lane} -> {change.new_release})" if change.lane else ""
                moved.append(
                    f"{shown[table]}: {release} {change.cause}{lane}, {', '.join(change.items)}"
                )
    cannot_say = [
        f"{shown[table]}: "
        + ("also " if table in tables else "cannot say, ")
        + f"enricher {', '.join(releases)} has no derivation record, so whether it changed "
        "this table is unknown"
        for table, releases in unknown.items()
    ]
    if moved:
        return _decide(
            name,
            f"{len(tables)} derived table(s) are derived differently by enricher {installed} than "
            f"by {enriched_with}",
            moved
            + cannot_say
            + ([_SOURCES_NOTE.format(file=shown[SOURCES_CSV])] if SOURCES_CSV in tables else [])
            + [
                "a table re-derived by the installed enricher can differ from the one here. "
                "refresh_sidecar re-derives one and captures the old file first. Your call.",
            ],
        )
    if unknown:
        return _blocked(name, "; ".join(cannot_say))
    return _clear(
        name,
        f"no enricher release after {enriched_with} up to {installed} declares a change to "
        f"{_listed(shown.values())}",
    )


def _is_indel(row: Mapping[str, str | None]) -> bool:
    ref = (row.get("ref") or "").strip()
    alts = [a.strip() for a in (row.get("alts") or "").split(",") if a.strip()]
    return bool(ref) and any(len(alt) != len(ref) for alt in alts)


def indels_not_left_aligned(spec_dir: Path) -> AuditSignal:
    """Indels the enricher checked against the reference and found not left-aligned (RM185).

    `resolution.csv`'s `left_aligned` is the enricher's verdict (format RM270): `false` means
    the row's spelling is not the leftmost one in its repeat. A caller writes the leftmost, so
    a position-and-reference join (just-dna-lite's) misses the row on every sample carrying
    the event, and ClinVar's readers miss it too (F198); only `vrs_id` still joins. A row
    with an empty verdict was not checked, which is reported as such, never as aligned.
    """
    name = "indels_not_left_aligned"
    try:
        resolution = resolve_sidecar(spec_dir, RESOLUTION_CSV)
    except SidecarCollision as exc:
        return _blocked(name, str(exc))
    if resolution is None or not resolution.is_file():
        return _blocked(
            name,
            f"there is no {RESOLUTION_CSV} yet, so no indel's spelling was checked against the "
            "reference: run enrich_module first",
        )
    indels = [row for row in read_rows(resolution) if _is_indel(row)]
    if not indels:
        return _clear(name, f"{RESOLUTION_CSV} carries no insertion or deletion")

    def label(row: Mapping[str, str | None]) -> str:
        key = (row.get("variant_key") or "").strip()
        spelled = f"{row.get('chrom')}:{row.get('start')} {row.get('ref')}>{row.get('alts')}"
        return key if key and key != spelled else spelled

    with resolution.open(encoding="utf-8", newline="") as handle:
        header = next(csv.reader(handle), [])
    if "left_aligned" not in header:
        # F331: a table written before format RM270 has no verdict column at all. That is a
        # module from an earlier format, not a reference the enricher failed to read.
        return _blocked(
            name,
            f"{RESOLUTION_CSV} was written before the enricher recorded a left_aligned verdict "
            f"(format RM270), so none of its {len(indels)} indel(s) "
            f"({_listed(sorted({label(row) for row in indels}))}) was checked: enrich_module "
            "adds the column and writes each verdict",
        )

    verdicts = [(row, (row.get("left_aligned") or "").strip().lower()) for row in indels]
    shifted = sorted({label(row) for row, v in verdicts if v == "false"})
    unchecked = sorted({label(row) for row, v in verdicts if v not in ("true", "false")})
    if shifted:
        detail = [
            f"not left-aligned: {_listed(shifted)}",
            "Rewrite each at its leftmost position in the repeat, the spelling a variant caller "
            "writes, then run enrich_module again; the vrs_id stays the same. A sample's VCF "
            "joins the row as it stands only through vrs_id, so a position join misses it.",
        ]
        if unchecked:
            detail.append(f"{len(unchecked)} more indel(s) carry no verdict: {_listed(unchecked)}")
        return _decide(
            name,
            f"{len(shifted)} of {len(indels)} indel(s) are spelled to the right of their "
            "leftmost position",
            detail,
        )
    if unchecked:
        return _blocked(
            name,
            f"{len(unchecked)} of {len(indels)} indel(s) carry no left_aligned verdict "
            f"({_listed(unchecked)}): the enricher read no reference for them, so whether they "
            "are left-aligned is unknown. enrich_module with the reference reachable (or "
            "sequence_uri) writes the verdict",
        )
    return _clear(name, f"all {len(indels)} indel(s) were checked left-aligned by the enricher")


SIGNALS = (
    weight_scale,
    checks_that_never_ran,
    findings_without_detail,
    effect_size_is_its_own_z,
    clinical_claims_without_studies,
    directional_claims_without_studies,
    sidecar_rows_nothing_authors,
    haplotype_sites_without_ref,
    indels_not_left_aligned,
)


def run(
    spec_dir: Path, enriched_with: str | None = None
) -> tuple[list[AuditSignal], list[AuditSignal], list[AuditSignal]]:
    """Every signal, split into decide / clear / could-not-compute."""
    computed = [signal(spec_dir) for signal in SIGNALS]
    computed.append(derivations_changed_since(spec_dir, enriched_with))
    return (
        [s for s in computed if s.state == "decide"],
        [s for s in computed if s.state == "clear"],
        [s for s in computed if s.state == "not_computed"],
    )
