"""Reading a log before the catalog keeps it forever (RM25).

**The calibration is the point of this file.** `assets/logs/quote-remediation.log`
is a real log that really travelled to two polygon rehearsals, and it must come
back clean — a check that flags an honest hand-written run log is a check whose
false positives will teach everyone to ignore it.

The positive cases are built here rather than committed. A real agent transcript
is 450 KB of somebody else's system prompts, and committing one to prove a
scanner works would be the leak the scanner exists to prevent. Where a value is
constructed below, its **shape** is the subject under test and the value carries
no information — which is the one case §2's "no fabricated example value" rule is
not about.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from conftest import offline_settings

from just_module_creator.logscan import LONG_LINE, WITHHELD, logs_in, scan_file, scan_text

FIXTURE = Path(__file__).resolve().parent.parent / "assets" / "logs" / "quote-remediation.log"


def test_the_honest_run_log_is_clean() -> None:
    """The calibration case. If this ever flags, fix the scanner, not the log.

    It is 73 lines of hand-written provenance naming the model that did the work
    and stating that no human read the articles — exactly what a published log
    should look like.
    """
    assert scan_file(FIXTURE) == []
    # And it must really be the file that travelled, not an empty stand-in.
    body = FIXTURE.read_text(encoding="utf-8")
    assert "provenance_quote remediation" in body
    assert "human_confirmation" in body


def test_the_word_token_alone_is_not_a_credential() -> None:
    """The fixture says "every rsID token" — a wordlist scanner would flag it.

    Credential detection is on SHAPE: a name, an assignment, and a value with
    real length. This is the specific false positive that was measured before the
    scanner was written.
    """
    assert scan_text("Each of the 26 cited PMIDs was retrieved and every rsID token matched") == []
    assert scan_text("the access token was rotated") == []


def test_an_assigned_credential_is_flagged() -> None:
    """Shape under test; the value is a run of one character and means nothing."""
    flags = scan_text("api_key=" + "A" * 32)
    assert [f.kind for f in flags] == ["credential_shaped"]


def test_a_flag_does_not_reprint_the_whole_line() -> None:
    """A finding that echoes a credential in full has copied it somewhere new.

    This output is read by an agent whose transcript is itself retained, so the
    detail is a recognisable fragment and never the entire line.
    """
    secret = "B" * 400
    flags = scan_text(f"authorization: {secret}")
    assert flags and secret not in flags[0].detail
    assert WITHHELD in flags[0].detail


#: One line per shape, each value a run of one character: the shape is the subject.
#: The prefixed keys are the ones the first pattern missed (F227).
_SHAPES = {
    "assignment": "api_key = probe" + "Q" * 32,
    "password": "password: hunter2probeonly",
    "sk- key (Anthropic)": "sk-ant-api03-" + "x" * 40,
    "sk- key (OpenAI project)": "sk-proj-" + "x" * 40,
    "GitHub token (fine-grained)": "github_pat_11" + "x" * 40,
    "GitHub token (classic)": "ghp_" + "x" * 36,
    "Hugging Face token": "hf_" + "Z" * 36,
    "AWS key id": "AKIA" + "Q" * 16,
    "zuliprc key": "key=" + "Q" * 32,
}


@pytest.mark.parametrize("line", list(_SHAPES.values()), ids=list(_SHAPES))
def test_each_credential_shape_is_flagged_and_its_value_withheld(line: str) -> None:
    """F227: a short line came back whole, and the hyphenated `sk-` keys matched nothing.

    The value is whatever follows the recognisable prefix or the assignment; it must
    not survive into `detail` on a short line, where cutting by length never helped.
    """
    flags = scan_text(f"run 3 started\n{line}\nrun 3 ended")
    assert [f.kind for f in flags] == ["credential_shaped"]
    assert WITHHELD in flags[0].detail
    tail = line[-12:]
    assert tail not in flags[0].detail


def test_a_credential_at_the_head_of_a_long_line_is_withheld() -> None:
    """F227's third copy: cutting at 120 characters kept the head, where the password was."""
    flags = scan_text("password: hunter2probeonly " + "y" * 150)
    assert [f.kind for f in flags] == ["credential_shaped"]
    assert "hunter2probeonly" not in flags[0].detail
    assert flags[0].detail.endswith("…")


def test_the_word_key_in_prose_is_not_a_zuliprc_line() -> None:
    """`key=` counts only as a whole line holding a long value, a zuliprc's shape."""
    assert scan_text("the key = rs4988235 row was kept") == []
    assert scan_text("sorted by key=" + "Q" * 32 + " then by gene") == []


def test_an_absolute_path_is_flagged_and_a_url_path_is_not() -> None:
    """`/api/v1/` in a URL is not a filesystem path, and flagging it would be noise."""
    real = "wrote /data/sources/just-module-creator/out/module.parquet"
    assert [f.kind for f in scan_text(real)] == ["absolute_path"]

    assert scan_text("GET https://example.org/api/v1/paper/search?query=lactase") == []


def test_a_system_prompt_sized_line_is_flagged() -> None:
    """Measured signature: the honest fixture tops out at 92 characters.

    A real submitted transcript carries single lines past 8000. The threshold sits
    far above the first and far below the second, so neither is a close call.
    """
    assert scan_text("x" * (LONG_LINE + 1))[0].kind == "very_long_line"
    assert scan_text("x" * (LONG_LINE - 1)) == []

    longest = max(len(line) for line in FIXTURE.read_text(encoding="utf-8").splitlines())
    assert longest < LONG_LINE / 10, "the clean fixture should not be anywhere near the threshold"


def test_it_finds_every_log_a_compile_would_ship(tmp_path: Path) -> None:
    """What the compile ships, not a glob of ours (F159).

    The glob was `*.log` while compiler 0.8 shipped `.jsonl`, `.json`, `.md` and `.txt` from
    `logs/` too, so a provenance ledger went to the registry unscanned. The negatives anchor the
    other side: an SVG and a hidden path stay behind, so the list is not simply "everything".
    """
    spec = tmp_path / "spec"
    (spec / "logs" / "nested").mkdir(parents=True)
    (spec / "logs" / "trace").mkdir()
    (spec / "logs" / ".cache").mkdir()
    for relative in ("run.log", "logs/researcher.log", "logs/nested/deep.log", "logs/notes.txt"):
        (spec / relative).write_text("clean\n", encoding="utf-8")
    (spec / "logs" / "trace" / "session.jsonl").write_text('{"v": 1}\n', encoding="utf-8")
    (spec / "logs" / "figure.svg").write_text("<svg/>\n", encoding="utf-8")
    (spec / "logs" / ".cache" / "state.json").write_text("{}\n", encoding="utf-8")

    assert [p.relative_to(spec).as_posix() for p in logs_in(spec)] == [
        "logs/nested/deep.log",
        "logs/notes.txt",
        "logs/researcher.log",
        "logs/trace/session.jsonl",
        "run.log",
    ]


def test_an_image_is_weighed_by_size_and_not_read_as_text(tmp_path: Path) -> None:
    """A PNG's bytes are not lines a reader could be surprised by."""
    image = tmp_path / "figure.png"
    # The PNG magic, then bytes that would read as a path if decoded as text.
    image.write_bytes(b"\x89PNG\r\n\x1a\n" + b"/home/somebody/secret.txt\n")
    assert scan_file(image) == []


async def test_review_logs_reports_and_changes_nothing(make_client, tmp_path: Path) -> None:
    """The tool is a read. It refuses nothing and it rewrites nothing."""
    spec = tmp_path / "spec"
    (spec / "logs").mkdir(parents=True)
    target = spec / "logs" / "run.log"
    target.write_text("resolved /home/somebody/uploads/paper.pdf\n", encoding="utf-8")
    before = target.read_bytes()

    async with make_client(offline_settings()) as client:
        data = (await client.call_tool("review_logs", {"spec_dir": str(spec)})).data

    assert data.logs == ["logs/run.log"]
    assert [f.kind for f in data.findings] == ["absolute_path"]
    assert data.total_bytes == len(before)
    assert "Nothing was changed" in data.note
    assert target.read_bytes() == before


async def test_a_module_with_no_logs_says_so(make_client, tmp_path: Path) -> None:
    """Absence is reported as absence, not as a clean bill of health."""
    spec = tmp_path / "spec"
    spec.mkdir()
    async with make_client(offline_settings()) as client:
        data = (await client.call_tool("review_logs", {"spec_dir": str(spec)})).data

    assert data.logs == [] and data.findings == [] and data.total_bytes == 0
    assert "No logs found" in data.note


@pytest.mark.parametrize("kind", ["absolute_path", "credential_shaped", "very_long_line"])
def test_findings_are_ordered_deterministically(kind: str) -> None:
    """Never from set iteration: this output is compared and read by an agent."""
    text = "\n".join(
        ["clean line", "/home/a/b.pdf", "api_key=" + "C" * 32, "x" * (LONG_LINE + 1)]
    )
    flags = scan_text(text)
    assert [f.line for f in flags] == sorted(f.line or 0 for f in flags)
    assert kind in {f.kind for f in flags}
