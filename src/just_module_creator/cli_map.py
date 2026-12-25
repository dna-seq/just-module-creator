"""What each upstream CLI command is on this surface (F132).

Upstream messages are written for upstream's CLIs: the closure warning says *"Run
`just-dna-compiler close <spec-dir>`"*, a missing snapshot says *"provision one with
`just-dna-enricher clinvar build`"*. An agent driving this server has `close_module` and
`provision_caches`, and nothing told it so. This module is the one map from a command to
its tool, read where upstream text crosses into a result.

The map is our own text, and it never edits upstream's: a result keeps upstream's message
byte for byte and carries this beside it (`on_this_surface`). A structured remedy key from
upstream would replace the text matching here; until then the match is on the command's
own name, which upstream's typer apps enumerate, and
`tests/test_cli_map.py` holds the map to that enumeration in both directions.

Every command is either mapped or abstained from with a reason. The prose twin, for a
reader rather than a result, is `skills/module-101/references/CLI.md`.
"""

from __future__ import annotations

import re
from collections.abc import Iterable

from just_dna_enricher.caches import CACHE_LANES
from just_dna_format.normalize import IDENTITY_AUTHORITY_KEYS

ENRICHER = "just-dna-enricher"
COMPILER = "just-dna-compiler"

# The authoring commands, hand-kept: what to call here instead. A value names tools that
# exist (the test checks every identifier-shaped name in it against the live listing).
_AUTHORING: dict[str, str] = {
    f"{COMPILER} validate": "validate_module",
    f"{COMPILER} compile": "compile_module",
    f"{COMPILER} signature": "module_signature",
    f"{COMPILER} verify": "verify_artifact",
    f"{COMPILER} close": "close_module",
    f"{COMPILER} reference": "authoring_reference",
    f"{COMPILER} reverse": "reverse_module",
    f"{COMPILER} template": "get_template",
    f"{COMPILER} stub": "get_template(stub=true)",
    f"{COMPILER} requirements": "table_requirements",
    f"{COMPILER} scaffold": "scaffold_module",
    f"{COMPILER} describe": "describe_table",
    f"{COMPILER} hint": "lint_rows",
    f"{ENRICHER} enrich": "enrich_module",
    f"{ENRICHER} vrs mint": "enrich_module (it mints VRS ids as it resolves)",
    f"{ENRICHER} enrich-and-compile": "enrich_module, then compile_module",
    f"{ENRICHER} frequencies": 'enrich_facts(passes=["frequencies"])',
    f"{ENRICHER} gene-metrics": 'enrich_facts(passes=["gene_metrics"])',
    f"{ENRICHER} dosage": 'enrich_facts(passes=["dosage"])',
    f"{ENRICHER} gwas": "enrich_gwas_effects",
    f"{ENRICHER} literature": "enrich_literature_pass",
    f"{ENRICHER} template": "get_template",
    f"{ENRICHER} draft": "draft_from_cpic",
    f"{ENRICHER} draft-clinpgx": "draft_from_clinpgx",
    f"{ENRICHER} draft-panel": (
        "draft_from_clinvar, draft_from_civic, draft_from_mitomap or draft_from_pubmind "
        "(one tool per authority)"
    ),
    f"{ENRICHER} draft-repeats": "draft_from_strchive",
    f"{ENRICHER} draft-model-terms": "draft_from_supplement",
    f"{ENRICHER} draft-gwas": "draft_from_gwas",
    f"{ENRICHER} gwas-summary-stats": "enrich_gwas_summary_stats",
    f"{ENRICHER} check-identifiers": "check_identifiers",
    f"{ENRICHER} hint recover": "lookup_old_assembly",
    f"{ENRICHER} check-acmg": "check_acmg",
    f"{ENRICHER} check-repeat-bands": "check_repeat_bands",
    f"{ENRICHER} pgx": "check_pgx",
    f"{ENRICHER} clinpgx check": "check_clinpgx",
    f"{ENRICHER} clinpgx check-labels": "check_drug_labels",
    f"{ENRICHER} alphagenome check": "check_variant_impact",
    f"{ENRICHER} litvar coverage": "check_literature_coverage",
    f"{ENRICHER} litvar gene": "lookup_litvar_gene",
    f"{ENRICHER} hint variant": "lookup_variant",
    f"{ENRICHER} hint citation": "lookup_citation",
    f"{ENRICHER} hint gene": 'lookup_identifier(kind="gene")',
    f"{ENRICHER} hint trait": 'lookup_identifier(kind="trait")',
    f"{ENRICHER} alphagenome expression": "enrich_expression_effects",
    f"{ENRICHER} cache status": "registry_caches, or provision_caches(dry_run=true)",
    f"{ENRICHER} cache pull": "provision_caches",
    f"{ENRICHER} cache verify": (
        "verify_caches (without `--repair`, which moves differing files aside for a pull: the "
        "host's step, which its next step names)"
    ),
    f"{ENRICHER} cache prepare": "provision_caches",
    # `refresh_sidecar` fills these tables the first time as well as re-deriving one that
    # exists (F197: an abstention here said otherwise and sent agents to the CLI). The
    # gene_validity sidecar runs ClinGen's pass and STRchive's together.
    f"{ENRICHER} gene-validity": 'refresh_sidecar(sidecar="gene_validity.csv")',
    f"{ENRICHER} strchive-validity": 'refresh_sidecar(sidecar="gene_validity.csv")',
    f"{ENRICHER} assertions": 'refresh_sidecar(sidecar="clinical_assertions.csv")',
    # 0.8's Open Targets and LD passes (the 0.8 ledger's gap 3): one call fills all three
    # Open Targets tables from the provisioned snapshot.
    f"{ENRICHER} opentargets enrich": 'refresh_sidecar(sidecar="locus_to_gene.csv")',
    f"{ENRICHER} ld-pairs": 'refresh_sidecar(sidecar="ld_pairs.csv")',
}

# Commands with no tool here, and why. The CLI is the route for each.
_OPERATOR = (
    "an operator's or publisher's step, deliberately not wrapped: it builds, publishes or "
    "prunes a shared snapshot rather than authoring a module"
)
_SIGNING = (
    "signing is the key holder's act and deliberately not wrapped: a server that held the "
    "private key would sign whatever its caller asked"
)
_ABSTAINED: dict[str, str] = {
    f"{COMPILER} keygen": _SIGNING,
    f"{COMPILER} sign": _SIGNING,
    f"{COMPILER} sweep": (
        "a release-sequence measurement that needs the previous compiler installed; the "
        "producer's, not an author's"
    ),
    f"{ENRICHER} upload": _OPERATOR,
    f"{ENRICHER} cache prune": _OPERATOR,
    f"{ENRICHER} cache rebuild": _OPERATOR,
    f"{ENRICHER} clinvar citations": _OPERATOR,
    f"{ENRICHER} civic citations": _OPERATOR,
    f"{ENRICHER} civic reproduce": _OPERATOR,
    f"{ENRICHER} atlas generate": (
        "generates the Atlas gRPC bindings once per source checkout; a released wheel "
        "carries them already"
    ),
    f"{ENRICHER} clinvar-gkm lookup": (
        "a diagnostic lookup of the placement witness every enrich already asks: its answer is "
        "recorded on each resolution.csv row (`placement_witness`, `placement_verdict`), and a "
        "placement two authorities disagree on is withheld and named in the run's warnings"
    ),
    f"{ENRICHER} clinvar-gkm currency": (
        "asks whether a built ClinVar-GKM snapshot is current, which is the operator's call "
        "to rebuild it, not an author's"
    ),
    f"{ENRICHER} fasta index": (
        "indexes a GRCh38 FASTA the host provides (no lane publishes one): a host's "
        "provisioning step, not an author's"
    ),
}


def _lane_commands() -> dict[str, str]:
    """Snapshot builds, generated from upstream's own lane roster rather than listed."""
    out: dict[str, str] = {}
    for lane in CACHE_LANES:
        build = getattr(lane, "build_command", None)
        if build:
            out[f"{ENRICHER} {build}"] = f'provision_caches(lanes=["{lane.name}"])'
    return out


# The publisher's half of a lane: pushing a built snapshot to where others pull it.
_PUBLISH = (
    "clinvar publish",
    "clinpgx publish",
    "clinpgx publish-labels",
    "cpic publish",
    "civic publish",
    "pubmind publish",
    "gnomad constraint publish",
    "strchive publish",
    "mitomap publish",
    "alphagenome publish",
    "clinvar-gkm publish",
    "opentargets publish",
    "dbsnp-history publish",
)

MAPPED: dict[str, str] = {**_lane_commands(), **_AUTHORING}
ABSTAINED: dict[str, str] = {
    **{f"{ENRICHER} {cmd}": _OPERATOR for cmd in _PUBLISH},
    **_ABSTAINED,
}

# A flag upstream text names on its own, without its command ("Re-run the enricher without
# --keep-par-twin", the compiler's pseudoautosomal line): the command, so the test can hold
# the flag to the option upstream registers, and what it is here. Hand-kept, like the
# authoring commands; a flag whose command is not mapped has no business here (F182's nit).
FLAGS: dict[str, tuple[str, str]] = {
    "--keep-par-twin": (
        f"{ENRICHER} enrich",
        "`enrich_module`'s `keep_par_twin` argument: true records both spellings of a "
        "pseudoautosomal locus, and the default, false, the X spelling alone",
    ),
    # F222: the answer-usage wording ("answer store off") names no command either.
    "--no-answer-store": (
        f"{ENRICHER} enrich",
        "`enrich_module`'s `answer_store` argument: false asks every source live, past the "
        "host's stored answers; `JUST_DNA_ANSWER_STORE` set empty does it for every tool",
    ),
    # F204: the compiler's no-sale refusal says "Re-run the enricher with a declared use
    # (`--use non-commercial`)", naming no command; a draft wrote those rows here.
    "--use": (
        f"{ENRICHER} draft-panel",
        "the `use` argument of the tool that wrote the rows (a `draft_from_*` tool, "
        "`refresh_sidecar`, `enrich_facts` or `enrich_gwas_effects`), spelled `non_commercial` "
        "or `non-commercial`",
    ),
    # F223: a verification record says "recorded rows are compared only under --rederive", and
    # several enricher lines say "`enrich --rederive` re-answers them", naming the flag with a
    # command spelling the map does not match. `enrich_module` has no such argument on purpose:
    # `refresh_sidecar` is the re-derive here (docs/UPSTREAM_COMPILER.md's register says why).
    "--rederive": (
        f"{ENRICHER} enrich",
        "`refresh_sidecar` here: it captures the table, re-derives it, and restores the capture "
        "if the answer comes back partial; for what `enrich_module` writes, "
        "`refresh_sidecar(sidecar='resolution.csv')` (with `subjects` to re-ask only named "
        "variant keys), or `'catalog_score_terms.csv'` for a "
        "bound PGS Catalog score's terms. A plain `enrich_module` re-run keeps "
        "the recorded row of every variant the module still names and compares none of "
        "them; a row for a variant no table names it drops, and `resolution_rows_dropped` "
        "names it, except a `source=manual` row, which it keeps",
    ),
    # 0.9 RM437: Ensembl's optional column groups. Not wrapped, on §5's deployment ground: no
    # authoring pass reads a group (only `locations.ensembl_group_dir` and the pull touch one);
    # the annotating engine, just-dna-lite's pipelines, reads them on its own host. Without
    # this line `cache pull` would read as `provision_caches`, which pulls no group.
    "--groups": (
        f"{ENRICHER} cache pull",
        "a host step: no tool here pulls an Ensembl column group, because no authoring pass "
        "reads one; the annotating engine does, on its own host (`cache pull --only ensembl "
        "--groups NAME --use ...` there). A group pulled already is re-pulled with the core, "
        "under its recorded declaration, when `provision_caches` refreshes Ensembl",
    ),
    # 0.9 RM467: the scoped re-derive and the scoped checks.
    "--rederive-subject": (
        f"{ENRICHER} enrich",
        "`refresh_sidecar(sidecar='resolution.csv', subjects=[...])`: it captures the table, "
        "re-asks only those variant keys in place, and reports upstream's `drift`",
    ),
    "--verify-written-only": (
        f"{ENRICHER} enrich",
        "`enrich_module`'s `verify_written_only` argument: the row checks read only the rows "
        "the run writes, and `checks_scoped_to_written` says so",
    ),
    # F247: the registry-stamped-key refusal offers "the compiler CLI's --strip-identity". Not
    # wrapped, on §5's deployment ground: stripping is the publishing consumer's step (the
    # registry strips the keys when it publishes), and an author's remedy is the refusal's
    # first one, leaving them out. The keys are upstream's set, never a list of ours.
    "--strip-identity": (
        f"{COMPILER} validate",
        "the publishing consumer's step, which no tool here takes: the registry strips "
        + ", ".join(f"`{key}`" for key in sorted(IDENTITY_AUTHORITY_KEYS))
        + " when it publishes. Delete them from `module_spec.yaml`, and `validate_module` "
        "and `compile_module` take the spec",
    ),
    "--sequence-uri": (
        f"{ENRICHER} enrich",
        "the `sequence_uri` argument of `enrich_module` (which also mints what `vrs mint` "
        "does), `draft_from_cpic` and `draft_from_civic`: an indexed GRCh38 FASTA on this host",
    ),
}

# Longest first, so `clinpgx build-labels` is tried before `clinpgx build`, and a command
# must end at a boundary that is not part of a longer command name.
_KNOWN = sorted({**MAPPED, **ABSTAINED, **FLAGS}, key=len, reverse=True)
_PATTERN = re.compile("|".join(rf"(?<![\w-]){re.escape(cmd)}(?![\w-])" for cmd in _KNOWN))


def describe(command: str) -> str:
    """One line saying what `command` (or a flag in `FLAGS`) is here."""
    if command in FLAGS:
        return f"`{command}` is {FLAGS[command][1]}."
    if command in MAPPED:
        return f"`{command}` is `{MAPPED[command]}` on this surface."
    return f"`{command}` has no tool here ({ABSTAINED[command]}); use the CLI."


def on_this_surface(text: str) -> str | None:
    """What the CLI commands `text` names are here, or None when it names none."""
    seen: list[str] = []
    for match in _PATTERN.finditer(text or ""):
        if match.group(0) not in seen:
            seen.append(match.group(0))
    return " ".join(describe(cmd) for cmd in seen) or None


def for_messages(texts: Iterable[str]) -> list[str]:
    """`on_this_surface` over several messages, one line per distinct command."""
    lines: list[str] = []
    for text in texts:
        for match in _PATTERN.finditer(text or ""):
            line = describe(match.group(0))
            if line not in lines:
                lines.append(line)
    return lines
