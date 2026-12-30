"""The skills are a shipped surface and had no test. This is the guard.

Twenty documents, ~5,000 lines, loaded by an agent rather than imported by code —
so nothing here failed when a link broke, when a skill named one that no longer
shipped, or when a file grew past the size where it stops being read properly.
The 1431-line monolith that was dismantled on 2026-08-20 got that way partly
because no gate ever said it had.

**Two kinds of document, and the difference is who invokes them.** A `SKILL.md`
is a COMMAND: `/`-invocable, listed in every session's prompt, and written for a
person deciding what they want. A `GUIDE.md` is the same content with no
frontmatter contract to the user — it is loaded by a router, by path, when an
agent reaches that step. Thirteen skills became guides at 0.24.0 because a menu of
twenty entries is a menu nobody reads, and because most of them are steps an agent
is mid-way through rather than anything a person types. **The cost of that move is
auto-loading**: a guide cannot be matched from its description any more, so the
router has to name it — which is what `test_every_guide_is_reachable_from_a_command`
holds.

These are structural checks only. Whether a skill is *correct* is what the
dossiers, the dogfooding loop and upstream's own docs are for; what a test can
hold is that the surface is well-formed and internally consistent.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml
from just_dna_compiler import cli as compiler_cli
from just_dna_compiler import draft, hints
from just_dna_enricher import cli as enricher_cli
from just_dna_format import vocab
from just_dna_format.vocab import RETIRED_WARNING_CODES, VALID_ERROR_CODES, VALID_WARNING_CODES

from just_module_creator import toolbox
from just_module_creator.tools.refresh import REWRITTEN_WHOLE

SKILLS = Path(__file__).resolve().parent.parent / "skills"

#: Anthropic's published limits for a portable skill. `name` is also the directory
#: name, and `description` is the whole of what an agent matches a request against.
_NAME_MAX = 64
_DESCRIPTION_MAX = 1024

#: "Keep SKILL.md under 500 lines. Move detailed reference material to separate
#: files." A file past this stops being read as a whole, which is the failure the
#: split was for.
_BODY_MAX = 500

_RESERVED = ("anthropic", "claude")

#: The six fields a skill may carry outside Claude Code. Anything else makes the
#: skill unpackageable elsewhere, and it is a hard error rather than an ignored key.
_LEGAL_FRONTMATTER = {
    "name",
    "description",
    "license",
    "compatibility",
    "metadata",
    "allowed-tools",
}


def _skills() -> list[Path]:
    return sorted(p for p in SKILLS.iterdir() if (p / "SKILL.md").is_file())


def _guides() -> list[Path]:
    return sorted(p for p in SKILLS.iterdir() if (p / "GUIDE.md").is_file())


def _document(path: Path) -> Path:
    """The one markdown file that IS this directory — command or guide."""
    return path / ("SKILL.md" if (path / "SKILL.md").is_file() else "GUIDE.md")


def _split(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    match = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    assert match, f"{path} has no YAML frontmatter"
    return yaml.safe_load(match.group(1)) or {}, match.group(2)


COMMANDS = _skills()
GUIDES = _guides()
ALL = sorted(COMMANDS + GUIDES)
NAMES = {p.name for p in ALL}
COMMAND_NAMES = {p.name for p in COMMANDS}

#: What a person may type. Seven, deliberately: the menu is the first thing a user
#: meets, and twenty entries of it were unreadable. Each is something somebody
#: arrives WANTING — make one, work out what this is, find the papers, publish it,
#: decode this message, run it on my genome, open it again — rather than a step an
#: agent happens to be on.
_EXPECTED_COMMANDS = {
    "create-module",
    "module-status",
    "module-revise",
    "find-evidence",
    "module-publish",
    "module-symptom",
    "module-install-local",
}


def test_the_command_menu_is_what_a_person_would_ask_for():
    """The `/` menu, pinned by name rather than by count.

    A skill added here shows up in every user's menu and in every session's prompt,
    so it is a decision rather than a side effect: twenty entries cost 14,688
    characters of prompt and asked a layman to choose between `module-curate` and
    `module-enrich`. If a new command belongs here, change this set on purpose.

    **The criterion is whether the person can recognise they want it.** Each of
    these seven is something somebody arrives able to name — make one, work out
    what this directory is, find the papers, publish it, decode this message, run it
    on my genome, open it again. `module-101` is the case that proves the rule and
    the reason it is a guide: whoever needs the overview does not know they need it,
    and whoever knows what it is has stopped needing it. A menu entry serves neither,
    while an agent that spots a beginner and loads it serves the first. Anything with
    that shape is a guide, however useful.
    """
    assert COMMAND_NAMES == _EXPECTED_COMMANDS, {
        "unexpected": sorted(COMMAND_NAMES - _EXPECTED_COMMANDS),
        "missing": sorted(_EXPECTED_COMMANDS - COMMAND_NAMES),
    }


def test_the_document_set_is_what_the_manifest_promises():
    """A document added or removed without the count moving is the drift this catches."""
    assert len(ALL) == 22, f"documents shipped: {sorted(NAMES)}"


#: `create-module` is the one skill whose *shape* is pinned rather than only its
#: frontmatter. The name shipped a 1431-line procedure until 2026-08-20 and was
#: deleted; it came back on 2026-08-21 as a router, on the owner's instruction, and
#: the risk it carries is regrowth rather than absence. The old guard here asserted
#: the name was gone — this one asserts what it may hold.
_ROUTER_MAX = 200


def test_the_router_routes_and_does_not_regrow_into_the_procedure():
    """Half the body ceiling, and it must name every stage it routes to.

    A router that names a stage it cannot reach is a dead end; a router past this
    size has started carrying the stage's work, which is exactly how the monolith
    happened the first time.
    """
    front, body = _split(SKILLS / "create-module" / "SKILL.md")
    lines = len(body.splitlines())
    assert lines <= _ROUTER_MAX, (
        f"{lines} lines. `create-module` routes to the stage that owns the step; a "
        "procedure growing back into it is what CLAUDE.md warns about by name"
    )

    spine = {
        "module-start",
        "module-draft",
        "module-curate",
        "module-enrich",
        "module-check",
        "module-compile",
        "module-close",
        "module-publish",
    }
    named = {name for name in NAMES if f"`{name}`" in body}
    assert spine <= named, f"the router does not name {sorted(spine - named)}"

    # The two doors are entered sideways, and a router that only knows the spine
    # sends a second-pass author through a first pass.
    assert {"module-revise", "module-status"} <= named


@pytest.mark.parametrize("skill", ALL, ids=lambda p: p.name)
def test_frontmatter_is_portable_and_within_the_published_limits(skill: Path):
    front, _ = _split(_document(skill))
    extra = set(front) - _LEGAL_FRONTMATTER
    assert not extra, f"{extra} would make this skill unpackageable outside Claude Code"

    name = front.get("name", "")
    assert name == skill.name, "the frontmatter name must match the directory"
    assert len(name) <= _NAME_MAX
    assert re.fullmatch(r"[a-z0-9-]+", name), "lowercase letters, digits and hyphens only"
    assert not any(word in name for word in _RESERVED)

    description = " ".join((front.get("description") or "").split())
    assert description, "the description is the whole of what an agent matches against"
    assert len(description) <= _DESCRIPTION_MAX, (
        f"{len(description)} chars; over the limit the tail is what gets truncated, "
        "and the tail is where the trigger phrases are"
    )


@pytest.mark.parametrize("skill", ALL, ids=lambda p: p.name)
def test_the_body_stays_under_the_size_where_it_stops_being_read(skill: Path):
    _, body = _split(_document(skill))
    lines = len(body.splitlines())
    assert lines <= _BODY_MAX, (
        f"{lines} lines. Move detail into references/ — a file this size is one an "
        "agent loads whole to answer any question, which is how the monolith happened"
    )


#: Where a skill delegated a whole subject to a reference, the stub left behind must
#: stay a stub. `find-evidence` is the measured case: it hit the 500-line ceiling on
#: 2026-09-01 and three of its four subjects had already grown past the point where a
#: section is a summary rather than a signpost. Each entry is (skill, heading, ceiling).
_DELEGATED_SECTIONS = (
    ("find-evidence", "## What may honestly go in `provenance_quote`", 30),
    ("find-evidence", "## Copyright: free to read is not free to reuse", 30),
)


@pytest.mark.parametrize(
    ("skill_name", "heading", "ceiling"),
    _DELEGATED_SECTIONS,
    ids=lambda v: v if isinstance(v, str) else str(v),
)
def test_a_delegated_section_stays_a_signpost(skill_name: str, heading: str, ceiling: int):
    """The body ceiling is a whole-file budget, so one section can eat it silently.

    `find-evidence` reached 520 lines with 197 of them under one heading — the quote
    rules, which by then were a reference living inside a skill. Trimming the file to
    fit would have kept the shape and only shortened the prose, which is how the
    monolith grew the first time: the fix is that the subject moved out and what stays
    is a signpost carrying the one fact that decides whether to open it.

    A stub over this ceiling means the section is re-growing. Move the new material
    into the reference it delegates to, rather than raising the number here.
    """
    document = _document(SKILLS / skill_name)
    body = document.read_text(encoding="utf-8")
    assert heading in body, f"{skill_name} no longer has {heading!r} — update this guard"
    section = body.split(heading, 1)[1]
    section = section.split("\n## ", 1)[0]
    lines = len([line for line in section.splitlines() if line.strip()])
    assert lines <= ceiling, (
        f"{skill_name}'s {heading!r} is {lines} non-blank lines, over {ceiling}. It "
        "delegates to a reference, so it must stay a signpost — move the detail there. "
        "The whole-file ceiling cannot catch this: one section can grow while the file "
        "shrinks elsewhere."
    )
    assert "references/" in section, (
        f"{skill_name}'s {heading!r} delegates its subject but names no reference, "
        "so a reader has a summary and no way to the full rules"
    )


@pytest.mark.parametrize("skill", ALL, ids=lambda p: p.name)
def test_every_skill_it_names_actually_ships(skill: Path):
    """A pointer to a skill that does not exist is a dead end an agent cannot recover from."""
    text = _document(skill).read_text(encoding="utf-8")
    named = set(re.findall(r"`(module-[a-z0-9-]+|find-evidence|create-module)`", text))
    # No floor on `named`: a document that names no other skill is legitimate, so an
    # empty parse is a real answer here rather than a broken instrument. `NAMES` is the
    # side that must not empty, and it is floored where it is built.
    missing = named - NAMES
    assert not missing, f"{skill.name} points at {sorted(missing)}"


@pytest.mark.parametrize(
    "markdown", sorted(SKILLS.rglob("*.md")), ids=lambda p: str(p.relative_to(SKILLS))
)
def test_every_relative_link_resolves(markdown: Path):
    text = markdown.read_text(encoding="utf-8")
    for target in re.findall(r"\]\(([^)#][^)]*\.md)\)", text):
        if "://" in target:  # an absolute URL (another repo's doc) is not a relative link
            continue
        assert (markdown.parent / target).resolve().is_file(), (
            f"{markdown.relative_to(SKILLS)} links to {target}, which does not exist"
        )


def test_the_shared_references_are_where_every_skill_says_they_are():
    """`SYMPTOMS.md` and `CLI.md` are read *from* every stage, so they live with the map.

    They moved out of the deleted procedure skill on 2026-08-20 and thirteen skills
    point at the new path; a move without the pointers is a broken surface.
    """
    for name in ("SYMPTOMS.md", "CLI.md"):
        assert (SKILLS / "module-101" / "references" / name).is_file()

    pointing = [
        d for d in ALL
        if "../module-101/references/SYMPTOMS.md" in _document(d).read_text(encoding="utf-8")
    ]
    assert len(pointing) >= 10, "the stage guides should route symptom lookups to one place"


def test_the_symptom_table_names_warning_codes_upstream_still_emits():
    """A code in an entry's title is how a `warnings_summary` key is looked up here.

    Upstream's result models keep each warning's code only as a count in `warnings_summary`,
    so the code is the join between a result and this table. A code named here must be a
    live member of `VALID_WARNING_CODES` or, since 0.14, `VALID_ERROR_CODES`; a retired one may
    appear only on a line that says it is retired, for a reader holding an older manifest.
    """
    text = (SKILLS / "module-101" / "references" / "SYMPTOMS.md").read_text(encoding="utf-8")
    # A code titles an entry as `**`code`:`, `**`code`,` or `**`code`**`; a title that merely opens
    # with a backticked word (`validate` says ...) is prose, not a code.
    titled = set(re.findall(r"^\*\*`([a-z0-9_]+)`(?=[:,*])", text, flags=re.MULTILINE))
    named = {code for code in VALID_WARNING_CODES if f"`{code}`" in text}

    assert "rsid_placements_disagree" in titled, "the instrument must find the code it is surest of"
    assert len(titled) >= 8, titled
    # Since 0.14 (RM378) an error carries a code too, from its own closed set.
    coded = VALID_WARNING_CODES | VALID_ERROR_CODES
    assert titled <= coded, titled - coded
    for code in named & set(RETIRED_WARNING_CODES):
        lines = [line for line in text.splitlines() if f"`{code}`" in line]
        assert lines and all("retired" in line for line in lines), (code, lines)
    assert not (titled & set(RETIRED_WARNING_CODES))


@pytest.mark.parametrize(
    "reference",
    sorted(p for p in SKILLS.rglob("references/*.md")),
    ids=lambda p: str(p.relative_to(SKILLS)),
)
def test_a_long_reference_opens_with_a_way_in(reference: Path):
    """Over ~100 lines a reference may be read partially, so the top must show its scope.

    A table of contents, or an audit banner naming what the file is — either tells a
    reader who got the first `head -100` whether the answer is further down.
    """
    lines = reference.read_text(encoding="utf-8").splitlines()
    if len(lines) <= 100:
        return
    head = "\n".join(lines[:40])
    assert "|" in head or ">" in head or "##" in head, (
        f"{reference.name} is {len(lines)} lines and its first 40 carry no index, "
        "banner or section heading"
    )


def test_a_referenced_job_is_cued_from_a_door_not_only_linked_to():
    """Link-reachability is not cue-reachability, and the difference cost a benchmark.

    `test_every_guide_is_reachable_from_a_command` walks the link graph, so it passed
    while `find-evidence/references/SUPPLEMENTARY.md` was unfindable in practice: both
    routers named `find-evidence` as *"which paper stands behind each claim"* and nothing
    said it also owns getting the supplementary table. Two independent agents, given the
    same task on 2026-08-30, each concluded "no plugin tool fetches supplementary
    material" — one inferred it from the MCP listing, the other reconstructed the ESM URL
    pattern from scratch over twelve blind probes. Neither ever opened the skill.

    So a router must name the *job*, not only the skill. This checks the one case that was
    measured; it is not a general theory of discoverability, and a second instance is the
    signal to generalise it rather than to add a second special case.
    """
    doors = [SKILLS / "create-module" / "SKILL.md", SKILLS / "module-start" / "GUIDE.md"]
    blind = []
    for door in doors:
        # Strip link TARGETS before looking: a path ending SUPPLEMENTARY.md satisfies a
        # naive substring search while telling a reader scanning the row nothing. The cue
        # has to be in the prose a router is actually read for.
        raw = door.read_text(encoding="utf-8")
        raw = re.sub(r"\]\([^)]*\)", "]", raw)  # link targets
        raw = re.sub(r"`[^`]*`", "", raw)  # code spans, which is how filenames appear
        prose = raw.lower()
        if "supplementar" not in prose:
            blind.append(door.name)
    assert not blind, (
        f"{blind} route to find-evidence without naming supplementary retrieval. An agent "
        "holding the paper and needing the table inside its supplement has no cue to open it."
    )


def test_the_stage_spine_is_complete_and_each_carries_its_lifecycle_stage():
    """Every stage an agent is taught must have somewhere to go."""
    spine = [
        "module-start",
        "module-draft",
        "module-curate",
        "module-enrich",
        "module-check",
        "module-compile",
        "module-close",
        "module-publish",
    ]
    assert set(spine) <= NAMES
    for name in spine:
        body = _document(SKILLS / name).read_text(encoding="utf-8")
        assert "**Lifecycle stage:**" in body, f"{name} does not say which stage it is"


@pytest.mark.parametrize("skill", ALL, ids=lambda p: p.name)
def test_the_retired_stance_only_appears_as_something_retired(skill: Path):
    """`RM15` retired "report, never repair" as a rule *of ours* on 2026-08-20.

    The phrase is not banned — three skills quote it in order to say it was retired,
    and one of those is the canonical statement of what replaced it. What is banned is
    stating it **as current**, so this asserts every occurrence sits near a word that
    marks it as past. It survives legitimately elsewhere too, describing what an
    *upstream* check does on a mismatch: true of the compiler, and not a rule here.
    """
    text = _document(skill).read_text(encoding="utf-8")
    marks = ("retired", "no longer", "used to", "until", "was the", "the format's")
    for match in re.finditer(r"[Rr]eport, never repair", text):
        window = text[max(0, match.start() - 300) : match.end() + 300].lower()
        assert any(mark in window for mark in marks), (
            f"{skill.name} states the retired stance as current, at character "
            f"{match.start()}. This layer writes; what it owes is the discriminator "
            "and a logged move"
        )


def test_every_guide_is_reachable_from_a_command():
    """A guide cannot be matched from its description, so a router has to name it.

    This is the whole cost of demoting thirteen skills, and the only thing that
    makes the demotion safe. Reachability is transitive — `module-refresh` is
    reached through `module-revise`, and the stage spine through `create-module` —
    so this walks the link graph from the seven commands rather than requiring
    every guide to be named by one.

    The repo has been here before, from the other direction: a `commands/` shim
    shadowed nine skills and the bodies never loaded, and every test then asserted
    that a shim ROUTED to a skill that shipped while none asserted that invoking
    the name DELIVERED one. So this asserts the thing an agent actually does —
    follow a link from the door it came in by.
    """
    reachable: set[str] = set()
    frontier = [d for d in COMMANDS]
    while frontier:
        current = frontier.pop()
        if current.name in reachable:
            continue
        reachable.add(current.name)
        text = _document(current).read_text(encoding="utf-8")
        for target in re.findall(r"\]\(\.\./([a-z0-9-]+)/GUIDE\.md\)", text):
            candidate = SKILLS / target
            if (candidate / "GUIDE.md").is_file() and target not in reachable:
                frontier.append(candidate)

    orphans = sorted({g.name for g in GUIDES} - reachable)
    assert not orphans, (
        f"no command links to {orphans}, directly or through another guide. A guide "
        "nothing names is content that cannot be loaded: it lost description matching "
        "when it stopped being a skill"
    )


def test_claude_md_names_every_skill_that_ships():
    """`CLAUDE.md`'s asset table is the roster an agent reads before touching anything.

    It had gone stale in the quiet way: `module-status` and `module-symptom` shipped and
    the table never learned them, so the layout tree's "sixteen skills" was right about
    the table and wrong about the directory. An agent reading the roster would conclude
    the two doors do not exist and write a third copy of what they hold — the drift
    `CLAUDE.md` warns about by name. Nothing failed, because nothing read it.

    Names only. Whether the table *describes* a skill well is a judgement, and a test
    that tried to hold that would fail on every rewording.
    """
    text = (SKILLS.parent / "CLAUDE.md").read_text(encoding="utf-8")
    marker = "### The agent assets this repo ships"
    # **A split on a heading that has moved yields a block, not an error**, and every name
    # is then "present" in it — the roster reads as complete because the haystack became
    # the whole file. `test_surface_and_auth.py` asserts its marker before splitting for
    # exactly this reason; this test did not, twelve files away.
    assert marker in text, "CLAUDE.md lost the asset-table heading this reads"
    table = text.split(marker, 1)[1].split("\n## 1.", 1)[0]
    assert 0 < len(table) < len(text), "the split produced the whole file or nothing"
    assert len(NAMES) >= 15, f"the skill roster enumerated {len(NAMES)} — did skills/ move?"
    # Plain substring, not a backtick span: the map is named through its path
    # (`skills/module-101/SKILL.md`) while the stage spine is named bare. Both are
    # the roster naming it, and the test holds the claim rather than the formatting.
    missing = sorted(name for name in NAMES if name not in table)
    assert not missing, (
        f"CLAUDE.md's asset table does not name {missing}. A skill absent from the roster "
        "is one the next agent rebuilds from scratch"
    )


# --------------------------------------------------------------------------- #
# A restated closed vocabulary goes stale the release after it is written
# --------------------------------------------------------------------------- #
def test_no_shipped_prose_enumerates_a_closed_vocabulary_upstream_owns():
    """Spell a vocabulary out and you have hand-kept it, whatever you called it.

    Found by format 0.7 adding `contested` to `VALID_DIRECTIONS` (RM150). Two
    places had written the four members out — `describe_table`'s own docstring,
    which is the tool whose whole claim is that it generates them, and the
    `activity_phenotype` dossier. Both became wrong the moment the vocabulary
    grew, and neither had anything that would say so.

    Scoped to *complete* enumerations on one line: naming a member to make a
    point ("`direction: neutral` looks like it agrees") is not a restatement, and
    the variants dossier does that legitimately several times. Only listing all
    of them is a claim about the set, and only that claim can go stale.
    """

    sets = {
        name: frozenset(getattr(vocab, name))
        for name in dir(vocab)
        if name.startswith("VALID_") and isinstance(getattr(vocab, name), frozenset | set)
    }
    assert sets, "no vocabularies found — the module moved and this test stopped testing"

    roots = [SKILLS, SKILLS.parent / "src"]
    offenders: list[str] = []
    for root in roots:
        for path in sorted(root.rglob("*")):
            if path.suffix not in {".md", ".py"} or not path.is_file():
                continue
            if path.name == Path(__file__).name:
                continue
            for lineno, line in enumerate(path.read_text().splitlines(), 1):
                for vocab_name, members in sets.items():
                    if len(members) < 3:
                        continue  # a one- or two-member set is a fact, not a list
                    if all(f"`{m}`" in line or f"{m}/" in line or f"/{m}" in line for m in members):
                        rel = path.relative_to(SKILLS.parent)
                        offenders.append(f"{rel}:{lineno} spells out {vocab_name}")
    assert not offenders, (
        "ask the tool for these instead of writing them down:\n  " + "\n  ".join(offenders)
    )


#: English number words a dossier actually uses, for the counted-claim guard below.
_NUMBER_WORDS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
    "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13,
    "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
    "nineteen": 19, "twenty": 20, "twenty-one": 21, "twenty-two": 22,
    "twenty-three": 23, "twenty-four": 24, "twenty-five": 25,
}


def test_a_counted_claim_about_a_vocabulary_still_counts_it_right():
    """`VALID_VERIFICATION_CHECKS` went 17 to 25 in one release, in eight dossier lines.

    CLAUDE.md § 8 already names this shape — *"a counted claim in prose rots exactly
    like a hand-kept list"* — with four worked examples, all of them found by hand.
    This is the mechanical half, and it is narrower than the enumeration guard beside
    it: it only fires on `<N> members` sitting on the same line as the vocabulary's
    own identifier, which is the sentence that asserts a size.

    A dated count is still allowed, because a measurement carrying its date stays true
    — but only if the date is on the same line, which is what makes it a measurement
    rather than a claim.
    """

    sets = {
        name: frozenset(getattr(vocab, name))
        for name in dir(vocab)
        if name.startswith("VALID_") and isinstance(getattr(vocab, name), frozenset | set)
    }
    counted = re.compile(
        r"\b(\d{1,3}|" + "|".join(sorted(_NUMBER_WORDS, key=len, reverse=True)) + r")\s+members\b",
        re.IGNORECASE,
    )
    dated = re.compile(r"\bas of\b|\b20\d\d-\d\d-\d\d\b", re.IGNORECASE)

    offenders: list[str] = []
    for root in (SKILLS, SKILLS.parent / "src", SKILLS.parent / "docs"):
        for path in sorted(root.rglob("*.md")) + sorted(root.rglob("*.py")):
            for lineno, line in enumerate(path.read_text().splitlines(), 1):
                for name, members in sets.items():
                    if name not in line:
                        continue
                    for token in counted.findall(line):
                        claimed = _NUMBER_WORDS.get(token.lower())
                        if claimed is None:
                            claimed = int(token) if token.isdigit() else None
                        if claimed is None or claimed == len(members):
                            continue
                        if dated.search(line):
                            continue  # a dated measurement is allowed to age
                        rel = path.relative_to(SKILLS.parent)
                        offenders.append(
                            f"{rel}:{lineno} says {token} members of {name}, which has "
                            f"{len(members)}"
                        )
    assert not offenders, (
        "state the rule and let the reader run the call, or date the measurement:\n  "
        + "\n  ".join(offenders)
    )


# --------------------------------------------------------------------------- #
# A reference that claims to be the full CLI surface must stay the full surface
# --------------------------------------------------------------------------- #
def test_the_cli_reference_names_every_command_both_toolchain_clis_ship():
    """`CLI.md` says it is *the* CLI surface, and it had gone ten commands short.

    Measured 2026-09-11 against the installed toolchain: `alphagenome`, `atlas`,
    `civic`, `pubmind`, `mane`, `strchive`, `mitomap`, `litvar`,
    `check-repeat-bands` and `draft-repeats` were all absent, along with the
    compiler's `sweep`. Every one arrived in a release we adopted — which is the
    point: a floor bump is not an adoption, and a document promising completeness
    is the one that must not be hand-kept against a surface that grows.

    Enumerated from the **installed** Typer apps rather than from `--help` text or
    a remembered list, so a command added upstream fails here on the next sync.
    Naming a command is all this asks; whether it is described *well* is the
    document's own business, and no test can hold that.

    **Scope, stated because the title over-claimed it:** root commands and group
    *names*. The enricher also has 43 subcommands inside its 17 groups (measured
    2026-09-11) and those are deliberately not asserted — `CLI.md` scopes that tier to
    a roster of groups and tells the reader to ask `caches.CACHE_LANES` instead of
    trusting the list, so a test demanding `mitomap publish` by name would be enforcing
    a promise the document declines to make. A sweep for them reports 27 "missing",
    which is a number about this assumption rather than about the document: several of
    the rest are named in forms a pair-match cannot read (`hint gene/trait`).
    """

    def commands(app) -> set[str]:
        named = {
            c.name or (c.callback.__name__.replace("_", "-") if c.callback else "")
            for c in app.registered_commands
        }
        groups = {
            g.name or (g.typer_instance.info.name if g.typer_instance else "")
            for g in app.registered_groups
        }
        return {n for n in named | groups if n}

    surface = commands(enricher_cli.app) | commands(compiler_cli.app)
    assert len(surface) > 25, "the enumeration found almost nothing — the app moved"

    text = (SKILLS / "module-101" / "references" / "CLI.md").read_text()
    missing = sorted(name for name in surface if name not in text)
    assert not missing, (
        "commands the toolchain ships and `CLI.md` does not name: " + ", ".join(missing)
    )


def test_the_wrapped_table_never_says_a_wrapped_tool_is_cli_only() -> None:
    """`CLI.md` promises to say what this server **deliberately does not wrap**, and that
    promise is the one that rots — twice now, in opposite ways.

    0.34.0 wrapped four drafting sources and the row still named three. 0.35.0 wrapped
    `check-acmg` and its row still said `—` in the tool column, i.e. *CLI only*. A
    document whose job is to name the gap is worse than silent when it names a gap that
    has closed: it sends an author to the CLI for something the plugin does, which is the
    ad-hoc route the product exists to remove.

    So: every row of that table whose tool column is `—` must not name a CLI command we
    in fact wrap. Enumerated from the live toolbox rather than a list here.
    """

    ours = {name for group in toolbox.GROUPS for name in group.tools} | set(toolbox.CORE)
    assert len(ours) > 40, "the tool enumeration found almost nothing"

    text = (SKILLS / "module-101" / "references" / "CLI.md").read_text()
    marker = "## What is wrapped, and what is not"
    assert marker in text, "the section this reads has been renamed"
    block = text.split(marker, 1)[1].split("\n## ", 1)[0]
    rows = [line for line in block.splitlines() if line.startswith("|") and "|" in line[1:]]
    assert 10 < len(rows) < 60, f"the table split found {len(rows)} rows — the heading moved"

    # CLI command -> the tool that wraps it. Only pairs where the CLI spelling is what the
    # table actually prints; a row claiming "—" while naming one of these is the defect.
    wrapped = {
        "check-acmg": "check_acmg",
        "check-repeat-bands": "check_repeat_bands",
        "litvar": "check_literature_coverage",
        "pgx": "check_pgx",
        "clinpgx check": "check_clinpgx",
        "clinpgx check-labels": "check_drug_labels",
        "alphagenome check": "check_variant_impact",
        "litvar gene": "lookup_litvar_gene",
        "draft-repeats": "draft_from_strchive",
        "civic": "draft_from_civic",
        "mitomap": "draft_from_mitomap",
        "pubmind": "draft_from_pubmind",
    }
    assert all(tool in ours for tool in wrapped.values()), (
        "this map names a tool that no longer exists — update it with the rename"
    )

    offenders = []
    for row in rows:
        cells = [c.strip() for c in row.strip("|").split("|")]
        if len(cells) < 3:
            continue
        tool_cell, cli_cell = cells[1], cells[2]
        if tool_cell not in {"—", "-", ""}:
            continue
        for command, tool in wrapped.items():
            # Whole command only: `clinpgx check` must not claim `clinpgx check-labels`.
            if f"`{command}`" in cli_cell or f"`{command} " in cli_cell:
                offenders.append(f"{cli_cell!r} is listed as CLI-only, but `{tool}` wraps it")
    assert not offenders, (
        "CLI.md's wrapped/not-wrapped table claims a gap that has closed:\n  "
        + "\n  ".join(offenders)
    )


# A table one dossier covers inside another's, named there by its file name.
_COVERED_INSIDE = {
    "clin_sig_authority_calls": "clin_sig_concordance",  # a parent and its detail, one page
    "sources": "licensing",  # licensing.csv's deprecated spelling, one table
    # 0.16 (RM761, RM762): an ancestry panel's six files are one table. The compiler refuses a
    # half-panel (`_PANEL_NEEDS`, five pairings), and an index in one file numbers the list members
    # in another, so no one of them can be decided on its own page.
    "ancestry_groups": "ancestry_markers",
    "ancestry_parameters": "ancestry_markers",
    "ancestry_loadings": "ancestry_markers",
    "ancestry_axes": "ancestry_markers",
    "ancestry_people": "ancestry_markers",
}


def test_every_table_upstream_names_has_a_dossier():
    """F173: CLAUDE.md says the dossiers cover `DERIVED_TABLE_MODELS ∪ DRAFTABLE`, and no test
    held it, so six tables arrived upstream with no page saying who fills which cell.

    Both sets are upstream's, read live, so a table added in a release fails here naming it.
    """

    tables = {Path(n).stem for n in (*hints.DERIVED_TABLE_MODELS, *draft.DRAFTABLE)}
    assert {"resolution", "variants"} <= tables, "the upstream sets moved; read them again"
    references = SKILLS / "module-tables" / "references"
    own = {p.stem for p in references.glob("*.md")}

    missing = sorted(t for t in tables if t not in own and t not in _COVERED_INSIDE)
    assert not missing, f"no dossier in {references} for: {missing}"
    for table, host in _COVERED_INSIDE.items():
        assert table in tables, f"{table} left upstream's sets; drop it from _COVERED_INSIDE"
        text = (references / f"{host}.md").read_text(encoding="utf-8")
        assert f"{table}.csv" in text, f"{host}.md no longer names {table}.csv"


def test_no_skill_passes_describe_spec_file_an_argument() -> None:
    """F256: four lines taught `describe_spec_file("overrides.csv")`; the tool takes none."""
    calls = [
        (path.relative_to(SKILLS), call)
        for path in SKILLS.rglob("*.md")
        for call in re.findall(r"describe_spec_file\([^)]*\)", path.read_text(encoding="utf-8"))
    ]
    assert calls  # the instrument: the skills do name the call
    assert [c for c in calls if c[1] != "describe_spec_file()"] == []


#: The sidecars a re-run takes rows out of, and by which rule. The first pair is held against
#: upstream's writer in `test_authoring.py`; the rest are read off `opentargets._replace_answered`
#: and `ld_pairs`' dropped orphans, which neither upstream nor this package names in one place.
_NOT_MERGED = {
    "clin_sig_concordance.csv",
    "clin_sig_authority_calls.csv",
    "locus_to_gene.csv",
    "colocalisations.csv",
    "consequences.csv",
    "ld_pairs.csv",
}


def test_the_guide_that_owns_re_runs_names_every_sidecar_that_does_not_merge() -> None:
    """F263, and F253 and F255 before it: the merge rule was stated without its exceptions.

    An author who believes it types a row into one of these and loses it on the next run. The
    owner guide names them all; any other page stating the rule for every sidecar names the pair
    `enrich_module` itself rewrites.
    """
    assert _NOT_MERGED >= REWRITTEN_WHOLE and len(REWRITTEN_WHOLE) == 2
    guide = (SKILLS / "module-refresh" / "GUIDE.md").read_text(encoding="utf-8")
    after = guide.split("## The one fact that governs everything here", 1)[1]
    opening = after.split("\n### ", 1)[0]
    assert "merge-not-clobber" in opening, "the rule moved; this test reads the wrong section"
    assert {name for name in _NOT_MERGED if name not in opening} == set()

    blanket = re.compile(
        r"\b(?:every|an existing|each)\s+(?:derived\s+)?sidecar\s+is\b[^.]{0,40}merge", re.I
    )
    stating = {
        path
        for path in SKILLS.rglob("*.md")
        if blanket.search(path.read_text(encoding="utf-8"))
    }
    assert SKILLS / "module-enrich" / "GUIDE.md" in stating, "the pattern finds nothing it should"
    silent = [p for p in stating if "concordance" not in p.read_text(encoding="utf-8")]
    assert not silent, silent
