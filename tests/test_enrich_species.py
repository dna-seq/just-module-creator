"""Enricher 0.14 on `enrich_module`'s report: what a run declined for the module's species and
what it did instead (RM667, RM683), and two findings upstream puts on the result (RM673, RM656).

The decline runs through upstream's real `enrich`, offline, on upstream's species proof module
(`reference_examples/fgf5_dog_long_hair/` at v0.14.1, its spec and its one variant row inline,
since only a reference example the suite measures whole is copied into `assets/`). The expected
source list is read off upstream's own table of which pass covers which taxa (`PASS_SPECIES`),
an independent producer from the run.
"""

from __future__ import annotations

from dataclasses import fields
from pathlib import Path

from conftest import offline_settings
from just_dna_enricher.enrich import EnrichmentResult
from just_dna_enricher.enrich.outcome import SpellableDeletion
from just_dna_enricher.ensembl_species import SpeciesLink
from just_dna_enricher.pass_species import PASS_SPECIES, SpeciesDecline
from just_dna_format.findings import CodedWarning

from just_module_creator.tools import passes

_DOG_SPEC = """schema_version: '1.0'
module:
  name: fgf5_dog_long_hair
  title: FGF5 long hair in the domestic dog
  description: The FGF5 Cys95Phe missense variant, associated with long hair across dog breeds.
  report_title: FGF5 long hair (dog)
genome_build: ROS_Cfam_1.0
species: 9615
species_name: Canis lupus familiaris
"""
_DOG_VARIANTS = (
    "rsid,chrom,start,ref,alts,genotype,state,conclusion,gene,phenotype,category\n"
    'rs851828354,32,4533621,G,T,T/T,neutral,"Two copies of the FGF5 Cys95Phe allele, the '
    'long-haired genotype.",FGF5,Long hair (coat length),coat\n'
)


def _dog(tmp_path: Path) -> Path:
    spec = tmp_path / "fgf5_dog_long_hair"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text(_DOG_SPEC, encoding="utf-8")
    (spec / "variants.csv").write_text(_DOG_VARIANTS, encoding="utf-8")
    return spec


async def test_an_animal_modules_enrich_says_what_it_declined_by_name(
    make_client, tmp_path
) -> None:
    """RM667: `enrich` declines its human sources for a dog and says so on the result; the
    report dropped it, so its empty lists read as a clean run."""
    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("enrich_module", {"spec_dir": str(_dog(tmp_path))})).data
    assert report.success, report.warnings
    assert report.declined is not None, "the instrument: upstream declined"
    assert (report.declined.pass_name, report.declined.source, report.declined.species) == (
        "enrich",
        PASS_SPECIES["enrich"].source,
        9615,
    )
    assert report.unresolved == [] and report.ref_mismatches == []
    line = next(w for w in report.warnings if "states species 9615" in w)
    assert "not asked, never clean" in line, line


async def test_the_species_link_and_the_two_findings_reach_the_report(
    make_client, tmp_path, monkeypatch
) -> None:
    """RM683, RM673, RM656: each field upstream fills is carried, in upstream's own types."""
    named = {f.name for f in fields(EnrichmentResult)}
    for name in (
        "species_link",
        "unplaced_mirrored",
        "spellable_deletions",
        "spellable_deletions_not_checked",
        "declined",
    ):
        assert name in named, f"upstream's field name {name!r}, so a rename fails here"
    spec = _dog(tmp_path)
    finding = CodedWarning(
        "unplaced_mirrored_genotype",
        "1 mirrored carrier genotype left unplaced by the proposed resolution.csv.",
    )

    class _Result:
        rows: list[object] = []
        unresolved: list[str] = []
        sources: list[str] = []
        ref_mismatches: list[str] = []
        clin_sig_conflicts: list[str] = []
        clin_sig_not_checked = None
        stale_rsids: list[str] = []
        vrs = None
        # The link comes beside a decline, never in place of it (registry 0.44's reading).
        declined = SpeciesDecline("enrich", PASS_SPECIES["enrich"].source, 9615)
        species_link = SpeciesLink(
            species="canis_lupus_familiaris",
            genome_build="ROS_Cfam_1.0",
            served="ROS_Cfam_1.0",
            outcome="asked",
        )
        unplaced_mirrored = finding
        # CFTR F508del (rs113993960) as ClinVar's GRCh38 VCF spells it.
        spellable_deletions = [SpellableDeletion("7", 117559590, "<DEL:3>", "ATCT", "A")]
        spellable_deletions_not_checked = "no_reference"

    monkeypatch.setattr(passes, "enrich", lambda *_a, **_k: _Result())
    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("enrich_module", {"spec_dir": str(spec)})).data

    assert report.declined is not None and report.declined.species == 9615
    line = next(w for w in report.warnings if "states species 9615" in w)
    assert "positions excepted (Ensembl's species was asked)" in line, line
    assert "species link: asked (it serves ROS_Cfam_1.0)" in line, line
    assert report.species_link.outcome == "asked"
    assert report.species_link.served == "ROS_Cfam_1.0"
    assert report.unplaced_mirrored == str(finding)
    assert [(d.chrom, d.start, d.token, d.ref, d.alt) for d in report.spellable_deletions] == [
        ("7", 117559590, "<DEL:3>", "ATCT", "A")
    ]
    assert report.spellable_deletions_not_checked == "no_reference"
    assert str(finding) in report.warnings
    assert any("1 symbolic deletion(s)" in w and "partial" in w for w in report.warnings)
