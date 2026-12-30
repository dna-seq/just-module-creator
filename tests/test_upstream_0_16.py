"""The 0.16 tool-surface changes, through the in-memory client (RM188, the adoption ledger).

Three arguments and two result fields crossed the boundary in this adoption, and each is a
pass-through: the question a test can answer is whether what the author asked for reaches upstream
unchanged, and whether what upstream answered reaches the author unchanged. Only the upstream call
is replaced, by one returning upstream's own result type through its own constructor; nothing here
mocks a transformation of ours, because the transformation of ours *is* the handover.
"""

import shutil

from conftest import REFERENCE_EXAMPLES, offline_settings
from just_dna_enricher.enrich.outcome import EnrichmentResult
from just_dna_enricher.pgx_draft import PgxDraftResult
from just_dna_enricher.prs_supplement_draft import SupplementDraftResult

from just_module_creator.tools import passes


async def test_enrich_module_hands_over_both_withheld_dictionaries(
    make_client, tmp_path, monkeypatch
) -> None:
    """RM731: the reasons an animal rsID went unplaced, including on a fully resolved run.

    `partially_withheld_rsids` is the one a reader loses: those rsIDs got a row from another
    placement, so they are absent from `unresolved` and `fully_resolved` is true over them. A
    report that dropped the field would look identical to a clean run.
    """
    spec = tmp_path / "hfe"
    shutil.copytree(REFERENCE_EXAMPLES / "hfe_hemochromatosis", spec)

    def fake(*_args, **_kwargs):
        return EnrichmentResult(
            rows=[],
            withheld_rsids={"ref_mismatch": ["rs1800562"]},
            partially_withheld_rsids={"ref_unreadable": ["rs1799945"]},
        )

    monkeypatch.setattr(passes, "enrich", fake)
    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("enrich_module", {"spec_dir": str(spec)})).data

    assert report.unresolved == [], "the point of the test is a run with nothing unresolved"
    assert report.withheld_rsids == {"ref_mismatch": ["rs1800562"]}
    assert report.partially_withheld_rsids == {"ref_unreadable": ["rs1799945"]}


async def test_an_unpatched_enrich_reports_withheld_as_empty_and_never_as_null(
    make_client, tmp_path
) -> None:
    """The companion to the above: `{}` is "none withheld", and it is what a real run gives.

    Null would mean the installed enricher never reported them, which is a different fact and the
    one a reader must not confuse with a clean run. Nothing is patched here.
    """
    spec = tmp_path / "hfe"
    shutil.copytree(REFERENCE_EXAMPLES / "hfe_hemochromatosis", spec)
    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("enrich_module", {"spec_dir": str(spec)})).data

    assert report.withheld_rsids == {}
    assert report.partially_withheld_rsids == {}


async def test_a_long_class_supplement_reaches_upstreams_drafter(
    make_client, tmp_path, monkeypatch
) -> None:
    """RM660: a table giving one class per row, bound by the header that names the class.

    `long_classes` is ordered (the equation order upstream replays), so the test pins the order
    and not just the membership.
    """
    spec = tmp_path / "hfe"
    shutil.copytree(REFERENCE_EXAMPLES / "hfe_hemochromatosis", spec)
    table = tmp_path / "terms.csv"
    table.write_text(
        "rsid,beta,outcome\nrs1800562,0.21,brown\nrs1799945,-0.08,blue\n", encoding="utf-8"
    )
    seen: dict[str, object] = {}

    def fake(_spec_dir, _file, **kwargs):
        seen.update(kwargs)
        return SupplementDraftResult()

    monkeypatch.setattr(passes, "draft_model_terms", fake)
    async with make_client(offline_settings()) as client:
        await client.call_tool(
            "draft_from_supplement",
            {
                "spec_dir": str(spec),
                "file": str(table),
                "model": "eye_colour",
                "source": "a paper's supplement",
                "use": "unstated",
                "columns": ["rsid=rsid", "coefficient=beta"],
                "long_class_column": "outcome",
                "long_classes": ["brown", "blue"],
                "reference_class": "green",
                "intercept_row": "intercept",
            },
        )

    assert seen["long_class_column"] == "outcome"
    assert seen["long_class"] == ("brown", "blue"), "upstream replays the classes in equation order"
    assert seen["reference_class"] == "green"
    assert seen["intercept_row"] == "intercept"


async def test_the_cpic_definitions_choice_reaches_upstream_unchanged(
    make_client, tmp_path, monkeypatch
) -> None:
    """RM755: three states, and `None` is not `False`.

    Omitting the choice keeps upstream's previous behaviour, so the tool must hand `None` over as
    `None` rather than resolving it to either answer on the author's behalf.
    """
    spec = tmp_path / "hfe"
    shutil.copytree(REFERENCE_EXAMPLES / "hfe_hemochromatosis", spec)
    seen: list[object] = []

    def fake(_spec_dir, _gene, **kwargs):
        seen.append(kwargs.get("definitions"))
        return PgxDraftResult(skipped=True)

    monkeypatch.setattr(passes, "draft_gene", fake)
    async with make_client(offline_settings()) as client:
        for asked in (True, False, None):
            args = {
                "spec_dir": str(spec),
                "gene": "CYP2C19",
                "use": "non_commercial",
                "offline": True,
            }
            if asked is not None:
                args["definitions"] = asked
            await client.call_tool("draft_from_cpic", args)

    assert seen == [True, False, None]
