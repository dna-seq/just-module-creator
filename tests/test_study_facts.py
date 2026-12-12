"""`study_facts` — the ancestry the module already holds (RM22).

Measured on `hfe_hemochromatosis` rather than on invented rows, because the
property that decides the tool's whole design only shows up in real Catalog
data: an `ancestry` is frequently a *joined string* naming several cohorts
("African American or Afro-Caribbean, European, Hispanic or Latin American"),
so which part belongs in a given `studies.csv` row is a judgement and the tool
must surface rather than fill.
"""

from __future__ import annotations

import csv
import shutil
from pathlib import Path

import pytest
from conftest import REFERENCE_EXAMPLES, offline_settings
from just_dna_format.spec import StudyRow, extract_pmids

REFERENCE = REFERENCE_EXAMPLES / "hfe_hemochromatosis"



@pytest.fixture
def spec(tmp_path: Path) -> Path:
    target = tmp_path / "spec"
    shutil.copytree(REFERENCE, target)
    return target


async def _facts(make_client, spec: Path):
    async with make_client(offline_settings()) as client:
        return (await client.call_tool("study_facts", {"spec_dir": str(spec)})).data


async def test_it_collapses_associations_to_studies(make_client, spec: Path) -> None:
    """`studies.csv` is per (paper, variant); ancestry is a property of the study.

    Ground truth computed from the fixture, so a change in the corpus moves the
    expectation with it rather than failing on a pasted number.
    """
    rows = list(csv.DictReader((spec / "gwas_effects.csv").open(encoding="utf-8")))
    studied = [r for r in rows if r.get("status") != "not_found"]
    expected = {(r.get("pmid") or None, r.get("study_accession") or None) for r in studied}

    data = await _facts(make_client, spec)

    assert {(s.pmid, s.study_accession) for s in data.studies} == expected
    assert sum(s.rows for s in data.studies) == len(studied)
    # Collapsing has to be doing something, or this test proves nothing.
    assert len(data.studies) < len(rows)


async def test_the_ancestry_is_carried_through_verbatim(make_client, spec: Path) -> None:
    """No normalising, no splitting, no picking one. It is the Catalog's own text.

    Splitting a joined ancestry here would be this layer inventing a per-row
    answer the Catalog never gave — the judgement the tool exists to hand back.
    """
    rows = list(csv.DictReader((spec / "gwas_effects.csv").open(encoding="utf-8")))
    from_file = {r["ancestry"] for r in rows if r.get("ancestry")}

    data = await _facts(make_client, spec)
    reported = {s.ancestry for s in data.studies if s.ancestry}

    assert reported <= from_file
    assert data.with_ancestry == sum(1 for s in data.studies if s.ancestry)
    # The fixture must contain a multi-cohort string, or the claim above is untested.
    assert any("," in a for a in from_file), "fixture should carry a joined ancestry"


async def test_a_blank_row_never_erases_an_answer_an_earlier_row_gave(
    make_client, spec: Path
) -> None:
    """First non-null wins per field.

    The fixture carries `not_found` rows with every study column empty, sharing
    the `(None, None)` key. Last-wins would let one of those blank the ancestry
    of a study that had one, which is a silent loss of the exact value the tool
    exists to surface.
    """
    path = spec / "gwas_effects.csv"
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    header = list(rows[0])

    donor = next(r for r in rows if r.get("ancestry") and r.get("pmid"))
    blank = dict.fromkeys(header, "")
    blank["association_id"] = "synthetic:blank-after"
    blank["pmid"] = donor["pmid"]
    blank["study_accession"] = donor["study_accession"]

    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=header)
        writer.writeheader()
        writer.writerows([*rows, blank])

    data = await _facts(make_client, spec)
    same = next(
        s
        for s in data.studies
        if s.pmid == donor["pmid"] and s.study_accession == donor["study_accession"]
    )
    assert same.ancestry == donor["ancestry"]


async def test_a_module_with_no_gwas_pass_is_told_so_rather_than_reported_empty(
    make_client, tmp_path: Path
) -> None:
    """An absent file is "the pass never ran", which is not "no ancestry exists"."""
    bare = tmp_path / "bare"
    bare.mkdir()

    data = await _facts(make_client, bare)

    assert data.studies == []
    assert data.with_ancestry == 0
    assert "not a defect" in data.note


async def test_not_found_rows_are_counted_apart_and_are_no_study(make_client, spec: Path) -> None:
    """F207: a `not_found` row says the Catalog has no association for a variant.

    It names no study, so reporting it as one (`pmid: null`, no ancestry) made "N studies,
    N-1 carrying an ancestry" read as a study the Catalog left blank.
    """
    rows = list(csv.DictReader((spec / "gwas_effects.csv").open(encoding="utf-8")))
    not_found = sum(1 for r in rows if r.get("status") == "not_found")
    assert not_found > 0, "the fixture must carry not_found rows, or this proves nothing"

    data = await _facts(make_client, spec)

    assert data.not_found_rows == not_found
    assert all(s.pmid or s.study_accession for s in data.studies)


async def test_it_says_how_many_cited_pmids_the_gwas_studies_cover(
    make_client, spec: Path
) -> None:
    """F207: the tool reads both files, so it says how far the join reaches.

    On the HFE example the GWAS studies and the clinical papers `studies.csv` cites barely
    meet; telling the author to "join on pmid" promised an answer the join does not give.
    """
    cited = {
        pmid
        for r in csv.DictReader((spec / "studies.csv").open(encoding="utf-8"))
        for pmid in extract_pmids(r.get("pmid") or "")
    }
    gwas = {
        pmid
        for r in csv.DictReader((spec / "gwas_effects.csv").open(encoding="utf-8"))
        for pmid in extract_pmids(r.get("pmid") or "")
    }
    assert cited and gwas, "both sides must be non-empty, or the count is vacuous"

    data = await _facts(make_client, spec)

    assert data.studies_csv_pmids == len(cited)
    assert data.joined_pmids == len(cited & gwas)
    assert f"{len(cited & gwas)} of the {len(cited)} PMIDs" in data.note


async def test_the_note_names_the_coded_ancestry_column_from_the_live_model(
    make_client, spec: Path
) -> None:
    """F206: 0.10's `studies.csv` has a coded `ancestry`; the note quotes its description.

    Read from the installed `StudyRow`, so a change upstream moves the sentence with it.
    """
    description = StudyRow.model_fields["ancestry"].description
    assert description

    data = await _facts(make_client, spec)

    assert description in data.note
    assert "`population` is free text" in data.note
