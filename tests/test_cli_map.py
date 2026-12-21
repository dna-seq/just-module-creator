"""F132: upstream text names its CLI commands; a result says what each one is here.

The map in `cli_map` is held to upstream's own typer apps in both directions, so a
command upstream adds without an entry fails here, and an entry naming a command or a
tool that does not exist fails too.
"""

from __future__ import annotations

import re
import shutil
from pathlib import Path

import just_dna_enricher
import typer
from just_dna_compiler import cli as compiler_cli
from just_dna_compiler.compiler import validate_spec
from just_dna_enricher import cli as enricher_cli
from just_dna_format.normalize import IDENTITY_AUTHORITY_KEYS

from just_module_creator import cli_map, routing, toolbox
from just_module_creator.models import LintFinding


def _leaves(app: typer.Typer, prefix: list[str]) -> set[str]:
    """Every runnable command, nested groups included (`gnomad constraint build`)."""
    out = {
        " ".join([*prefix, c.name or (c.callback.__name__.replace("_", "-") if c.callback else "")])
        for c in app.registered_commands
    }
    for group in app.registered_groups:
        if group.typer_instance is not None and group.name:
            out |= _leaves(group.typer_instance, [*prefix, group.name])
    return out


def _upstream() -> set[str]:
    return _leaves(enricher_cli.app, [cli_map.ENRICHER]) | _leaves(
        compiler_cli.app, [cli_map.COMPILER]
    )


def test_every_upstream_command_is_mapped_or_abstained_with_a_reason() -> None:
    upstream = _upstream()
    assert len(upstream) > 60, "the enumeration found almost nothing: the apps moved"
    assert "just-dna-enricher gnomad constraint build" in upstream, "the walk lost nested groups"
    covered = set(cli_map.MAPPED) | set(cli_map.ABSTAINED)
    assert not set(cli_map.MAPPED) & set(cli_map.ABSTAINED), "a command is both"
    missing = sorted(upstream - covered)
    assert not missing, (
        f"upstream ships {missing} with no entry in cli_map. Map it to the tool that does it "
        "here, or abstain with the reason no tool does."
    )
    # A lane's build may be an invocation, not a bare command (0.9's `ensembl_rsid_index` is
    # `cache rebuild --only ensembl_rsid_index`): its command part must be registered, and the
    # mapping stays whole so upstream text naming that invocation reads as the one lane.
    stale = sorted(c for c in covered if c.split(" --", 1)[0] not in upstream)
    assert not stale, f"cli_map names {stale}, which upstream does not register"
    assert cli_map.MAPPED["just-dna-compiler close"] == "close_module"


def test_every_tool_a_mapping_names_exists() -> None:
    ours = {name for group in toolbox.GROUPS for name in group.tools} | set(toolbox.CORE)
    assert "close_module" in ours, "the tool enumeration lost a tool it must hold"
    named = {
        word
        for value in cli_map.MAPPED.values()
        # A quoted argument value is data, not a tool (`sidecar="gene_validity.csv"`).
        for word in re.findall(r"\b[a-z]+(?:_[a-z]+)+\b", re.sub(r'"[^"]*"', "", value))
    }
    # Argument names and values that are not tools: lane names (`provision_caches(lanes=[...])`),
    # read from the installed lane registry so a new lane (0.9's `ensembl_rsid_index`) is not
    # mistaken for a tool, plus two argument names.
    lanes = {lane.name for lane in routing.CACHE_LANES}
    assert "mitomap_miss" in lanes, "the lane enumeration lost a lane it must hold"
    named -= lanes | {"dry_run", "gene_metrics"}
    assert "provision_caches" in named and "close_module" in named
    assert "refresh_sidecar" in named, "the first-fill mappings (F197) lost their tool"
    assert not named - ours, f"cli_map names tools that do not exist: {sorted(named - ours)}"


def test_a_lane_built_by_an_invocation_reads_as_that_lane() -> None:
    """`cache rebuild` is an operator's sweep; with `--only ensembl_rsid_index` it is one lane."""
    lane = next(lane for lane in routing.CACHE_LANES if lane.name == "ensembl_rsid_index")
    assert lane.build_command and " --" in lane.build_command
    line = cli_map.on_this_surface(f"Run `just-dna-enricher {lane.build_command}` first.")
    assert line is not None and 'lanes=["ensembl_rsid_index"]' in line
    bare = cli_map.on_this_surface("Run `just-dna-enricher cache rebuild` first.")
    assert bare is not None and "has no tool here" in bare


def test_a_longer_command_is_not_read_as_its_prefix() -> None:
    """`clinpgx build` is a prefix of `clinpgx build-labels`, and upstream quotes both."""
    text = "Build it: `just-dna-enricher clinpgx build-labels`."
    line = cli_map.on_this_surface(text)
    assert line is not None and 'lanes=["drug_labels"]' in line
    assert 'lanes=["clinpgx"]' not in line


def test_a_command_upstream_does_not_register_is_not_mapped() -> None:
    """Upstream text quotes `clinvar pull`, which no app registers: nothing to say about it."""
    assert cli_map.on_this_surface("Provision one with `just-dna-enricher clinvar pull`.") is None


def test_every_flag_mapped_is_an_option_upstream_registers() -> None:
    """A flag in `FLAGS` names its command, and that command takes it: a renamed or dropped
    upstream option fails here rather than leaving a translation of nothing."""
    assert "--keep-par-twin" in cli_map.FLAGS, "the anchor: the one flag this map began with"
    for flag, (command, _) in cli_map.FLAGS.items():
        assert command in cli_map.MAPPED, f"{flag}: its command {command} is not mapped"
        tool, *path = command.split(" ")
        app = enricher_cli.app if tool == cli_map.ENRICHER else compiler_cli.app
        node = typer.main.get_command(app)
        for name in path:
            node = node.commands[name]  # type: ignore[attr-defined]
        options = {opt for param in node.params for opt in param.opts}
        assert flag in options, f"{command} takes no {flag}"


def test_the_rederive_flag_names_refresh_sidecar_and_not_its_longer_neighbour() -> None:
    """F223: upstream's re-derive lines name `--rederive` alone or as `enrich --rederive`;
    here that act is `refresh_sidecar`. `--rederive-subject` is another option, matched as
    itself (0.9 RM467: `refresh_sidecar`'s `subjects`), never as its shorter neighbour."""
    line = cli_map.on_this_surface("recorded rows are compared only under --rederive")
    assert line is not None and "refresh_sidecar" in line
    assert cli_map.on_this_surface("`enrich --rederive` re-answers them (RM373).") is not None
    scoped = cli_map.on_this_surface("pass --rederive-subject rs1801133")
    assert scoped is not None and scoped.startswith("`--rederive-subject` is")
    assert "subjects=" in scoped


def test_the_pseudoautosomal_line_names_the_argument_here() -> None:
    """The compiler's own line (`just_dna_compiler.resolution`) names the flag without its
    command; the tester found it read untranslated after F182 (2026-12-01)."""
    line = cli_map.on_this_surface(
        "note that a standard GRCh38 analysis set hard-masks the Y PAR, so the Y row matches "
        "nothing there. Re-run the enricher without --keep-par-twin to record the X spelling alone."
    )
    assert line is not None and "keep_par_twin" in line and "enrich_module" in line


def test_the_stamped_key_refusal_says_the_flag_is_the_registrys_and_to_omit_the_key(
    tmp_path: Path,
) -> None:
    """F247: upstream's own refusal of an authored `namespace` offers "the compiler CLI's
    --strip-identity"; here no tool strips, so the line says whose step it is and names
    every key upstream stamps, read from upstream's set."""
    spec = tmp_path / "hfe"
    examples = Path(__file__).parent.parent / "assets/reference_examples"
    shutil.copytree(examples / "hfe_hemochromatosis", spec)
    yaml = spec / "module_spec.yaml"
    yaml.write_text(yaml.read_text().replace("module:\n", "module:\n  namespace: test-sheep\n", 1))
    refusals = [e for e in validate_spec(spec).errors if "--strip-identity" in e]
    assert len(refusals) == 1, "the instrument: upstream's refusal names the flag"
    line = cli_map.on_this_surface(refusals[0])
    assert line is not None and "`--strip-identity` is the publishing consumer's step" in line
    assert IDENTITY_AUTHORITY_KEYS and all(f"`{key}`" in line for key in IDENTITY_AUTHORITY_KEYS)


def test_an_upstream_finding_keeps_its_message_and_gains_the_mapping() -> None:
    message = "Run `just-dna-compiler close <spec-dir>` when the module is complete."
    finding = LintFinding(source="upstream", level="warning", message=message)
    assert finding.message == message
    assert finding.on_this_surface == "`just-dna-compiler close` is `close_module` on this surface."


async def test_the_closure_warning_names_close_module(client, spec_dir: Path) -> None:
    """The F132 trigger: the compiler's own closure warning on an unclosed spec."""
    out = await client.call_tool("validate_module", {"spec_dir": str(spec_dir), "strict": False})
    closure = [w for w in out.data.warnings if "just-dna-compiler close <spec-dir>" in w]
    assert closure, "the compiler no longer emits the closure warning this test reads"
    assert "`just-dna-compiler close` is `close_module` on this surface." in (
        out.data.on_this_surface
    )


def test_the_compilers_no_sale_refusal_names_the_use_argument_here() -> None:
    """F204: the refusal's remedy named only the CLI flag, and `on_this_surface` mapped
    `close` alone. The text is the compiler's own (`just_dna_compiler.manifest`)."""
    line = cli_map.on_this_surface(
        "licensing: ['pubmind'] contribute annotation-layer content under terms that forbid "
        "sale, and this module records no non-commercial declaration for them. Re-run the "
        "enricher with a declared use (`--use non-commercial`) to record one"
    )
    assert line is not None and "`use` argument" in line and "draft_from_" in line


def test_a_column_group_pull_is_a_host_step_until_a_pass_reads_a_group() -> None:
    """0.9 gap 3 (RM437): `cache pull --groups` is unwrapped because nothing we run reads a group.

    The ground is a fact about upstream's code, so it is guarded: the day an enricher module
    other than the pull and its locator calls `ensembl_group_dir`, a pass reads a group, and
    `provision_caches` owes the pull. Anchored on the locator itself, so an empty scan fails.
    """
    root = Path(just_dna_enricher.__file__).parent
    callers = {
        path.relative_to(root).as_posix()
        for path in root.rglob("*.py")
        if "ensembl_group_dir(" in path.read_text(encoding="utf-8")
    }
    assert "locations.py" in callers, "the locator moved; this scan no longer reads upstream"
    assert callers <= {"locations.py", "download.py", "cli/cache_commands.py"}, callers
    line = cli_map.on_this_surface(
        "run `just-dna-enricher cache pull --only ensembl --groups cadd`"
    )
    assert line is not None and "`--groups` is a host step" in line
