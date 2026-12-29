"""The prod/polygon split: which instance a call reaches, and with whose token.

Three properties are load-bearing here and each has a test that fails loudly:

* **Every registry tool takes a `target`**, so a new one cannot quietly inherit
  a single endpoint.
* **The defaults are asymmetric on purpose** — writes rehearse on the polygon,
  catalog reads ask production — and an accidental flip is the failure this
  whole split exists to prevent.
* **Credentials never cross instances.** The two registries keep separate
  databases, so a production token is not a weaker key on the polygon; it is a
  key for an account that is not there.

The suite stays hermetic: nothing here opens a socket. The refusals under test
happen before any request, which is exactly why they are worth having.
"""

from __future__ import annotations

import inspect
import json
import shutil
from pathlib import Path

import just_dna_registry
import pytest
from conftest import offline_settings
from fastmcp.exceptions import ToolError
from just_dna_format.manifest import Identity, ModuleManifest
from just_dna_registry.client import RegistryClient
from just_dna_registry.config import Settings as RegistrySettings
from just_dna_registry.errors import RegistryError, VersionMismatchError
from just_dna_registry.models.api import (
    EnrichmentReport,
    IdentifierCheck,
    ModuleCard,
    PublishedManifest,
    VersionRef,
)
from just_dna_registry.services.purge import module_name_prefix
from just_dna_registry.version import VersionInfo, compatibility_error

#: Everything that speaks to a registry, and which instance it must default to.
#: Writes rehearse; catalog reads ask the published world. `authenticate` is a
#: write in this sense — it stores a credential *for* an instance.
from just_module_creator import dryrun
from just_module_creator.auth import (
    GATED_TOOLS,
    unauthenticated_result,
)
from just_module_creator.models import NamespaceAvailability
from just_module_creator.server import INSTRUCTIONS
from just_module_creator.settings import (
    DEFAULT_POLYGON_URL,
    DEFAULT_REGISTRY_URL,
    RegistryTarget,
    Settings,
)
from just_module_creator.targets import (
    TEST_MODULE_PREFIX,
    TEST_NAMESPACE_PREFIX,
    UI_MODULE_ROUTE,
    UI_PREFIX,
    client_for,
    instance_note,
    module_page_url,
    polygon_naming_note,
    prod_refusal,
    throttle_note,
)
from just_module_creator.tools import registry, research
from just_module_creator.tools.registry import _preflight, _unauthenticated_preflight
from just_module_creator.tools.research import (
    CARD_FIELDS_LEFT_OUT,
    CARD_FIELDS_READ,
    _module_card,
    _search_next_step,
)

REGISTRY_TOOL_DEFAULTS = {
    "registry_register": "test",
    "authenticate": "test",
    "registry_whoami": "test",
    "registry_namespace_available": "test",
    "registry_claim_namespace": "test",
    "registry_publish": "test",
    "registry_delete_version": "test",
    "registry_delete_module": "test",
    "registry_rename_namespace": "test",
    "registry_rename_account": "test",
    "registry_rotate_key": "test",
    "registry_create_org": "test",
    "registry_create_org_namespace": "test",
    "registry_members": "test",
    "registry_profile": "test",
    "registry_star": "test",
    "registry_review": "test",
    "registry_reviews": None,
    # Yank is the one write whose real audience is production — a bad publish there is
    # what it exists for. It still defaults to the polygon like every other write: an
    # unaimed yank that silently delisted a production version would be the mistake this
    # tool exists to recover from, committed by the tool itself.
    "registry_yank": "test",
    "registry_unyank": "test",
    # The pre-flights follow the publish they precede: rehearse against the polygon,
    # because a dry run aimed at the wrong instance answers about the wrong catalog —
    # `published_as` is per-instance, so a production duplicate is invisible from the
    # polygon and vice versa.
    "registry_validate": "test",
    "registry_check": "test",
    # A write, so it rehearses like the others — and it is per-instance anyway: the
    # module it amends exists on one registry only.
    "registry_amend_readme": "test",
    "registry_amend_version": "test",
    "registry_set_subtitle": "test",
    # The catalog reads have NO default, and `None` here means exactly that. They
    # defaulted to production until 2026-08-21, which was right about the common case
    # and wrong about the common mistake: rehearse a publish on the polygon, read it
    # straight back, get a 404 from a *different* instance than you just wrote to, and
    # conclude the catalog is broken. A read cannot know which world was meant, so it
    # asks — the enum makes both options visible where the call is written.
    "registry_is_published": None,
    "registry_search": None,
    "registry_claims": None,
    "registry_stats": None,
    "registry_upgrade_status": None,
    "registry_get_module": None,
    "registry_download": None,
    # Health follows the write default so the common case — "confirm I am pointed at
    # the polygon before I rehearse" — needs no argument.
    "registry_health": "test",
    # A read of ONE box's snapshot lanes, so it requires a target like the catalog
    # reads and for the same reason: two deployments provision independently, and a
    # lane report from the instance you are not about to use answers the wrong
    # question. It is NOT the proxy-routing target — that is `JMC_PROXY_TARGET`,
    # which needs no argument because a routed hint writes nothing to any catalog.
    "registry_caches": None,
    # Registry 0.30: a keyed read of one deployment's snapshot lane. A read, so no default:
    # rows from the wrong instance would answer about a lane nobody asked.
    "registry_lane_lookup": None,
}


#: Registry tools whose `target` is an optional FILTER over this machine's saved state,
#: not the instance a call is aimed at. `registry_accounts` lists both instances when
#: `target` is omitted, and the actions that do reach an instance (`add`, and the
#: per-account ones) refuse without it — so neither default in the map above describes it.
_LOCAL_STATE_REGISTRY_TOOLS = ("registry_accounts",)


def _no_credentials(monkeypatch) -> None:
    """Say "this environment has no registry token", for all four variables.

    ``setenv(..., "")`` rather than ``delenv``: an empty value is how a test says
    "no credential" to a reader that does ``x or os.environ.get(...)``, and
    ``load_dotenv(override=False)`` skips a key that is merely absent. All four
    because a developer's own ``.env`` must never decide what a test asserts.
    """
    for var in ("JMC_API_KEY", "JMC_TEST_API_KEY", "REGISTRY_TOKEN", "REGISTRY_TEST_TOKEN"):
        monkeypatch.setenv(var, "")


async def _schemas(client) -> dict[str, dict]:
    return {t.name: t.input_schema for t in await client.list_tools()}


# --------------------------------------------------------------------------- #
# The prefixes are upstream's, and drift is a suite failure rather than a surprise
# --------------------------------------------------------------------------- #
def test_the_test_data_prefixes_match_the_ones_the_registry_enforces():
    """We duplicate two upstream values; this is what stops the copy going stale.

    They are duplicated rather than imported because both live outside the
    client's exported surface — see ``targets`` — so the guard has to be a test.
    """

    upstream_prefix = RegistrySettings.model_fields["test_data_prefix"].default
    assert upstream_prefix == TEST_NAMESPACE_PREFIX
    assert module_name_prefix(upstream_prefix) == TEST_MODULE_PREFIX


# --------------------------------------------------------------------------- #
# Endpoints and tokens
# --------------------------------------------------------------------------- #
def test_each_target_resolves_to_its_own_endpoint():
    settings = offline_settings()
    assert settings.registry_url_for("prod") == DEFAULT_REGISTRY_URL
    assert settings.registry_url_for("test") == DEFAULT_POLYGON_URL
    assert settings.registry_url_for("prod") != settings.registry_url_for("test")


def test_a_production_token_is_never_offered_to_the_polygon(monkeypatch):
    """No cross-instance fallback, in either direction."""
    _no_credentials(monkeypatch)
    settings = Settings(_env_file=None, api_key="mk_live_prod")  # type: ignore[call-arg]

    assert settings.registry_token("prod") == "mk_live_prod"
    assert settings.registry_token("test") is None, (
        "a production key on the polygon is an unknown key, not a weaker one"
    )

    settings = Settings(_env_file=None, test_api_key="mk_live_poly")  # type: ignore[call-arg]
    assert settings.registry_token("test") == "mk_live_poly"
    assert settings.registry_token("prod") is None


def test_the_toolchain_env_vars_are_read_per_instance(monkeypatch):
    _no_credentials(monkeypatch)
    monkeypatch.setenv("REGISTRY_TOKEN", "from-toolchain")
    monkeypatch.setenv("REGISTRY_TEST_TOKEN", "from-toolchain-test")
    settings = Settings(_env_file=None)  # type: ignore[call-arg]
    assert settings.registry_token("prod") == "from-toolchain"
    assert settings.registry_token("test") == "from-toolchain-test"


async def test_the_session_store_keeps_one_token_per_instance(make_client):
    """Authenticating against one instance must not unlock the other.

    The token lives in FastMCP session state under a key that carries the target,
    so this asserts the key is still two-axis: flatten it and the second
    `authenticate` would silently retarget the first. Driven through the client
    rather than against the resolver, because the store is now the framework's
    and a session is the only thing that has one.
    """
    async with make_client() as client:
        await client.call_tool("authenticate", {"token": "poly-key", "target": "test"})

        prod = await client.call_tool("registry_whoami", {"target": "prod"})
        assert prod.data.success is False
        assert "prod" in prod.data.message

        stored = await client.call_tool("authenticate", {"token": "prod-key", "target": "prod"})
        assert stored.data.authenticated is True
        assert stored.data.target == "prod"


def test_the_two_instances_read_different_http_headers():
    settings = offline_settings()
    assert settings.api_key_header_for("prod") != settings.api_key_header_for("test")


def test_the_unauthenticated_message_names_the_instance_and_its_variable():
    settings = offline_settings()
    prod = unauthenticated_result(settings, "prod")
    test = unauthenticated_result(settings, "test")

    assert "JMC_API_KEY" in prod.message and DEFAULT_REGISTRY_URL in prod.message
    assert "JMC_TEST_API_KEY" in test.message and DEFAULT_POLYGON_URL in test.message
    # F123: the durable route leads; the session-only and environment routes follow it.
    for refusal, target in ((prod, "prod"), (test, "test")):
        durable = refusal.message.index(f'registry_accounts(action="add", target={target!r}')
        assert durable < refusal.message.index("authenticate(token")
        assert durable < refusal.message.index("JMC_")
    assert prod.data == {"target": "prod", "registry_url": DEFAULT_REGISTRY_URL}
    assert test.data == {"target": "test", "registry_url": DEFAULT_POLYGON_URL}


# --------------------------------------------------------------------------- #
# The naming rules, checked before a round trip rather than after a 422
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize(
    ("kwargs", "expected"),
    [
        ({"namespace": "test-modules"}, True),
        ({"name": "test_panel"}, True),
        ({"namespace": "eric-mods", "name": "lactose_tolerance"}, False),
        # The hyphen/underscore split is upstream's, not a normalisation we may
        # apply: a module named `test-panel` is refused as an illegal name long
        # before anything asks whether it is test data.
        ({"namespace": "testing-lab"}, False),
    ],
)
def test_production_refuses_test_data_by_its_own_spelling(kwargs, expected):
    assert (prod_refusal("prod", **kwargs) is not None) is expected
    assert prod_refusal("test", **kwargs) is None, "the polygon is where test data belongs"


def test_an_unprefixed_polygon_rehearsal_is_advised_not_refused():
    note = polygon_naming_note("test", namespace="eric-mods", name="lactose_tolerance")
    assert note is not None and "purge-test-data" in note
    assert polygon_naming_note("test", namespace="test-mods", name="test_lactose") is None
    assert polygon_naming_note("prod", namespace="eric-mods") is None


# --------------------------------------------------------------------------- #
# The surface itself
# --------------------------------------------------------------------------- #
async def test_every_registry_tool_takes_a_target(make_client):
    """A new registry tool that forgets `target` fails here rather than in the field."""
    async with make_client() as client:
        schemas = await _schemas(client)

    registry_tools = {
        name for name in schemas if name.startswith("registry_") or name == "authenticate"
    }
    for name in _LOCAL_STATE_REGISTRY_TOOLS:
        assert name in registry_tools, f"{name} is not registered"
        target = schemas[name]["properties"]["target"]
        assert target.get("default") is None and "target" not in schemas[name].get("required", [])
    registry_tools -= set(_LOCAL_STATE_REGISTRY_TOOLS)
    assert registry_tools == set(REGISTRY_TOOL_DEFAULTS), (
        "a registry tool was added or renamed without deciding its default instance"
    )
    for name in registry_tools:
        assert "target" in schemas[name]["properties"], f"{name} cannot be aimed at an instance"


async def test_writes_rehearse_and_catalog_reads_refuse_to_guess(make_client):
    """The asymmetry is the design. A flip here is the accident it prevents.

    Writes default to the polygon because a forgotten target there costs nothing.
    Catalog reads default to nothing at all, because the cheap-vs-irreversible
    argument does not apply to them and a wrong-instance read is what makes somebody
    think the catalog is broken. `None` in the map means "required", and it is
    asserted twice: no default in the schema, and named in `required`.
    """
    async with make_client() as client:
        schemas = await _schemas(client)

    for name, expected in REGISTRY_TOOL_DEFAULTS.items():
        schema = schemas[name]
        actual = schema["properties"]["target"].get("default")
        assert actual == expected, f"{name} defaults to {actual!r}, expected {expected!r}"
        if expected is None:
            assert "target" in schema.get("required", []), (
                f"{name} has no default target but does not require one either, so an "
                "agent can still omit it and be answered about a world it did not name"
            )


#: The catalog reads that do NOT carry a `registry_` prefix, so the map above cannot
#: see them. `compare_to_published` asks the catalog what it holds for a module and
#: is a read in every sense that matters here; it was made target-required with the
#: other four on 2026-08-21 and nothing asserted it, because the guard globs on a
#: name rather than on what the tool does.
_UNPREFIXED_CATALOG_READS = ("compare_to_published",)

#: The instance-aimed tools that are neither `registry_*` nor catalog reads, with the
#: instance they default to. `remote_derive` uploads a spec to one deployment and gets a
#: derived tree back; it writes to no catalog, so it takes the WRITE default — the
#: polygon — on the standing reason that a forgotten target costs nothing on one box and
#: is irreversible on the other. It is here rather than in the map above because that map
#: globs on a name, and this one is called something else on purpose: the name says what
#: it does, not which subsystem it reaches.
_UNPREFIXED_INSTANCE_WRITES = {"remote_derive": "test", "remote_draft": "test"}


async def test_the_instance_aimed_tools_that_are_not_named_registry_anything_still_aim(
    make_client,
):
    """A third roster, for the same reason the second one exists.

    `test_every_registry_tool_takes_a_target` globs on `registry_*` and
    `_UNPREFIXED_CATALOG_READS` covers the reads that escape it. A tool that uploads a
    spec to one of two instances escapes both, and getting its default wrong is the
    class of mistake the whole target split exists to prevent.
    """
    async with make_client() as client:
        schemas = await _schemas(client)

    for name, expected in _UNPREFIXED_INSTANCE_WRITES.items():
        schema = schemas[name]
        assert "target" in schema["properties"], f"{name} cannot be aimed at an instance"
        assert schema["properties"]["target"].get("default") == expected, (
            f"{name} must default to {expected!r}: it reaches one of two instances, and "
            "the polygon is where an unaimed call costs nothing"
        )


async def test_the_catalog_reads_that_are_not_named_registry_anything_also_require_it(make_client):
    """A check is only as wide as the set it reads, and a prefix is not a set.

    Everything above enumerates `registry_*`. A tool that reaches the same two
    instances under a different name is invisible to it, which is how a fifth
    catalog read shipped target-required with no test saying so.
    """
    async with make_client() as client:
        schemas = await _schemas(client)

    for name in _UNPREFIXED_CATALOG_READS:
        schema = schemas[name]
        assert "target" in schema["properties"], f"{name} cannot be aimed at an instance"
        assert schema["properties"]["target"].get("default") is None, (
            f"{name} reads a catalog and must not guess which one"
        )
        assert "target" in schema.get("required", []), (
            f"{name} has no default target but does not require one either"
        )


async def test_the_delete_verbs_refuse_production_before_sending_anything(make_client):
    """Polygon-only, and the refusal is ours: a 405 from the far end is not an answer.

    Reaching the network would fail the offline ceiling instead, so a passing
    assertion here also proves nothing was sent.
    """
    async with make_client() as client:
        for tool, args in (
            (
                "registry_delete_version",
                {"namespace": "eric-mods", "name": "lactose_tolerance", "version": "1.0.0"},
            ),
            ("registry_delete_module", {"namespace": "eric-mods", "name": "lactose_tolerance"}),
        ):
            result = await client.call_tool(tool, {**args, "target": "prod"})
            payload = result.structured_content or {}
            assert payload.get("success") is False
            assert "yank" in payload.get("message", ""), (
                "the refusal has to name what production offers instead"
            )


async def test_publishing_test_data_to_production_is_refused_locally(make_client):
    async with make_client() as client:
        result = await client.call_tool(
            "registry_publish",
            {
                "namespace": "test-modules",
                "name": "lactose_tolerance",
                "version": "1.0.0",
                "spec_dir": ".",
                "target": "prod",
            },
        )
    payload = result.structured_content or {}
    assert payload.get("success") is False
    assert "test_data_on_prod" in payload.get("message", "")


async def test_the_instructions_teach_the_split(make_client):
    """The tiers doc is the agent's map; a split it does not mention is not adopted."""

    assert 'target="test"' in INSTRUCTIONS and 'target="prod"' in INSTRUCTIONS
    assert "polygon" in INSTRUCTIONS


# --------------------------------------------------------------------------- #
# The declared target is verified by the server (F16, closed by registry 0.13)
# --------------------------------------------------------------------------- #
def test_a_client_pins_the_mode_its_target_names():
    """Our config says which instance we *meant*; the guard checks which answered.

    `expect_mode` is why `targets.py` no longer has to end with "we deliberately
    do not verify this". It costs no request — upstream asserts it lazily, on the
    calls that spend something — so it is passed uniformly rather than per site.
    """
    settings = offline_settings()

    assert client_for("test", settings)._expect_mode == "test"
    assert client_for("prod", settings)._expect_mode == "prod"


def test_the_mode_pin_uses_the_url_for_the_same_target():
    """A pin naming one instance while the URL names the other would be worse than none."""
    settings = offline_settings()

    pairs: tuple[tuple[RegistryTarget, str], ...] = (
        ("test", DEFAULT_POLYGON_URL),
        ("prod", DEFAULT_REGISTRY_URL),
    )
    for target, url in pairs:
        client = client_for(target, settings)
        assert client.base_url == url.rstrip("/")
        assert client._expect_mode == target


def test_every_client_in_the_server_is_built_through_client_for():
    """The guard is only real if no site constructs a client of its own.

    Asserted against the source rather than by behaviour: a forgotten
    `RegistryClient(...)` somewhere would publish to an unverified instance, and
    that is exactly the failure that cannot be undone.
    """

    root = Path(__file__).resolve().parent.parent / "src" / "just_module_creator"
    offenders = {
        path.relative_to(root).as_posix()
        for path in root.rglob("*.py")
        if path.name != "targets.py" and "RegistryClient(" in path.read_text()
    }
    assert not offenders, f"construct these through targets.client_for: {sorted(offenders)}"


def test_a_token_reaches_the_client_and_absence_of_one_does_not_invent_a_header():
    settings = offline_settings()

    with_token = client_for("test", settings, token="abc")
    assert with_token._http.headers["Authorization"] == "Bearer abc"
    # No token means no header at all, not an empty bearer.
    assert "Authorization" not in client_for("test", settings)._http.headers


# --------------------------------------------------------------------------- #
# The server-side pre-flights (RM8): a verdict, and what is not one
# --------------------------------------------------------------------------- #
class _Stats:
    def model_dump(self):
        return {"variant_count": 2, "study_count": 1}


class _Validation:
    """Shaped like upstream's ValidationReport. Only the fields we project."""

    def __init__(self, **kw):
        self.valid = kw.get("valid", True)
        self.strict = kw.get("strict", True)
        self.errors = kw.get("errors", [])
        self.warnings = kw.get("warnings", [])
        self.info = kw.get("info", [])
        self.stats = _Stats()
        self.content_signature = kw.get("content_signature", "sig-abc")
        self.name_matches_path = kw.get("name_matches_path", True)
        self.published_as = kw.get("published_as", [])
        self.published_elsewhere = kw.get("published_elsewhere", [])
        self.would_publish_module_level = kw.get("would_publish_module_level", True)


class _Check:
    def __init__(self, validation, **kw):
        self.validation = validation
        self.enrichment = kw.get("enrichment")
        self.skipped_reason = kw.get("skipped_reason")
        self.would_publish = kw.get("would_publish", False)
        self.elapsed_seconds = 1.5


def _Enrichment(**kw):
    """Upstream's own model: a hand-shaped stand-in carried only what we read (`F44`)."""

    return EnrichmentReport(**kw)


def _project(report):
    return _preflight(
        report,
        spec_dir="/tmp/spec",
        namespace="test-ns",
        name="m",
        target="test",
        registry_url="https://polygon",
        requested=() if isinstance(report, _Check) else None,
    )


def test_a_validate_has_no_verdict_and_that_is_the_honest_value() -> None:
    """`/validate` never runs the network tier, so it has nothing to report.

    Defaulting `verdict` to False would read as "would not publish" — a skip
    producing a negative verdict, which is the same error as a skip producing a
    positive one.
    """
    out = _project(_Validation())

    assert out.verdict is None
    assert out.module_level_clear is True
    # And the next step says what the clear answer does NOT mean.
    assert "not" in out.next_step.lower() and "publish" in out.next_step.lower()


def test_module_level_clear_is_never_worded_as_will_publish() -> None:
    """Upstream named the field carefully; the wrapper must not undo that.

    The phrase may appear, but only inside its own negation — so this checks the
    disclaimer is there, rather than banning a substring that a correct sentence
    legitimately contains.
    """
    out = _project(_Validation())

    assert "NOT" in out.next_step, "a clear module-level answer must disclaim being a green light"
    assert "registry_check" in out.next_step, "and must point at the call that does decide"


def test_a_skipped_tier_leaves_the_verdict_null_rather_than_false() -> None:
    """`skipped_reason` means the dry run never reached a verdict."""
    invalid = _Validation(
        valid=False, errors=["variants.csv: bad row"], would_publish_module_level=False
    )
    out = _project(_Check(invalid, skipped_reason="invalid_spec", would_publish=False))

    assert out.verdict is None, "a skipped tier must not report a boolean verdict"
    assert out.verdict_unavailable == "invalid_spec"
    assert any("validation error" in b for b in out.blocking)


def test_unreachable_rsids_turn_a_false_verdict_into_rerun_not_fix() -> None:
    """The S20 distinction, carried all the way to the author's next action.

    A strict publish against an unreachable Ensembl really does refuse, so the
    verdict is honestly False — but the variant may be perfectly findable, and
    telling the author to fix their spec would have them delete real rows.
    """
    enrichment = _Enrichment(unresolved=["rs6567160"], unreachable_rsids=["rs6567160"])
    out = _project(_Check(_Validation(), enrichment=enrichment, would_publish=False))

    assert out.verdict is False
    assert out.rerun_rather_than_fix == ["rs6567160"]
    # The action, not the wording: re-run comes first, and the author is not sent
    # to change the spec — which would have them delete rows that are perfectly real.
    assert "re-run" in out.next_step.lower()
    assert "before changing the spec" in out.next_step.lower()
    # And it is listed as unchecked, not as a defect in the module.
    assert any("could not be ASKED" in u for u in out.unchecked)


def test_an_offline_check_sends_unreachable_rsids_to_an_online_rerun() -> None:
    """Offline, `unreachable_rsids` holds what the registry's snapshot could not place (RM170).

    The installed enricher folds an unreadable lane's leftovers into the list offline
    (`snapshot_unreachable`), so "re-run" alone would repeat the same offline answer forever.
    """
    enrichment = _Enrichment(
        unresolved=["rs6567160"], unreachable_rsids=["rs6567160"], offline=True
    )
    out = _project(_Check(_Validation(), enrichment=enrichment, would_publish=False))

    assert out.verdict is False
    assert out.rerun_rather_than_fix == ["rs6567160"]
    assert "offline=false" in out.next_step
    assert "before changing the spec" in out.next_step.lower()
    [line] = [u for u in out.unchecked if "could not be ASKED" in u]
    assert "offline=false" in line and "registry_caches" in line
    assert "live Ensembl did not answer" not in line
    # RM178: the online re-run it points at is refused over the instance's subject cap.
    assert "enrich_max_variants" in line and str(dryrun.ONLINE_CHECK_CAP_DEFAULT) in line
    # And the next step that sends the author online says the cap itself.
    assert "enrich_max_variants" in out.next_step
    assert str(dryrun.ONLINE_CHECK_CAP_DEFAULT) in out.next_step


def test_an_offline_rerun_beside_a_spec_defect_names_the_online_cap_too() -> None:
    """The two-reasons step sends the author online as well, so it carries the same cap."""
    enrichment = _Enrichment(
        unresolved=["rs6567160"], unreachable_rsids=["rs6567160"], offline=True
    )
    invalid = _Validation(errors=["variants.csv: bad row"])
    out = _project(_Check(invalid, enrichment=enrichment, would_publish=False))

    assert out.next_step.startswith("Would not publish, for two kinds of reason")
    assert "offline=false" in out.next_step
    assert str(dryrun.ONLINE_CHECK_CAP_DEFAULT) in out.next_step


def test_a_live_rerun_does_not_carry_the_online_cap() -> None:
    """Online already, the cap is not news: only an offline check's step names it."""
    enrichment = _Enrichment(unresolved=["rs6567160"], unreachable_rsids=["rs6567160"])
    out = _project(_Check(_Validation(), enrichment=enrichment, would_publish=False))

    assert "re-run" in out.next_step.lower()
    assert "enrich_max_variants" not in out.next_step


def test_a_check_that_could_not_run_is_listed_not_dropped() -> None:
    """`clin_sig_not_checked` never blocks, and must never vanish either."""
    enrichment = _Enrichment(clin_sig_not_checked="no ClinVar snapshot on this deployment")
    out = _project(_Check(_Validation(), enrichment=enrichment, would_publish=True))

    assert out.verdict is True
    assert any("clin_sig" in u for u in out.unchecked)
    # It is not a reason a publish would fail.
    assert not any("clin_sig" in b for b in out.blocking)


def test_identifier_findings_are_reported_as_never_moving_the_verdict() -> None:
    """A publish does not run that pass, so a finding predicts nothing about one."""

    identifiers = IdentifierCheck(
        checked_traits=1,
        checked_genes=1,
        stale_traits=["EFO_0004340 is obsolete"],
        gene_loci=["rs2252481 is on chromosome 6, but HGNC puts NEGR1 on chromosome 1"],
    )

    out = _project(
        _Check(_Validation(), enrichment=_Enrichment(identifiers=identifiers), would_publish=True)
    )

    assert out.verdict is True
    joined = " ".join(out.non_blocking)
    assert "NEVER moves the verdict" in joined
    assert "different chromosome" in joined
    assert not out.blocking


def test_a_duplicate_is_blocking_and_says_a_yank_does_not_free_it() -> None:
    """The trap: a yanked match still 409s, so "yanked" must not read as "gone"."""

    class _Ref:
        namespace, name, version, yanked = "someone", "same_data", "1.0.0", True

    out = _project(
        _Validation(
            published_as=[_Ref()], published_elsewhere=[_Ref()], would_publish_module_level=False
        )
    )

    assert out.published_as[0].canonical_id == "someone/same_data@1.0.0"
    assert out.published_as[0].yanked is True
    blocking = " ".join(out.blocking)
    assert "409" in blocking
    assert "yank" in blocking.lower()


def test_no_token_is_not_a_negative_verdict() -> None:
    """The failure shape this whole model exists to avoid."""

    out = _unauthenticated_preflight(spec_dir="/tmp/spec", namespace="ns", name="m", target="test")

    assert out.verdict is None
    assert out.verdict_unavailable == "no_registry_token"
    assert not out.blocking, "nothing was checked, so nothing can be reported as blocking"
    assert "validate_module" in out.next_step


def test_no_token_leaves_the_plain_booleans_null_rather_than_false() -> None:
    """`D22`: the three-valued fields were honest and the two-valued ones beside them lied.

    Measured with no token stored, on a module that `validate_module(strict=true)`
    passes clean: `verdict` was null with `verdict_unavailable` naming the reason,
    and right beside it `valid: false` on that clean spec and
    `name_matches_path: false` for a spec dir and a `module.name` that do match.
    Both were unrun checks reading as failed ones, and `valid` is the field a
    caller branches on because it is named the same as `validate_module`'s.

    A check that could not run is not a check that passed, and it is not a check
    that failed either. `registry_url` goes the same way: no instance answered,
    so naming one would claim a request that never left.
    """

    out = _unauthenticated_preflight(spec_dir="/tmp/spec", namespace="ns", name="m", target="test")

    assert out.valid is None, "nothing was validated, so `valid` is unknown rather than false"
    assert out.name_matches_path is None, "the name was never compared against the path"
    assert out.registry_url is None, "no registry answered, so none may be named as having"
    # The fields that were already honest stay untouched.
    assert out.verdict is None
    assert out.verdict_unavailable == "no_registry_token"


def test_no_token_leaves_the_composed_gate_null_too() -> None:
    """`module_level_clear` composes three gates, and without a token none is asked.

    It stayed `false` while the two beside it became null, on the reasoning that
    nothing had established it was clear. True — and the same mistake one step along:
    `false` asserts that something module-level BLOCKS a publish, which is exactly as
    unestablished as the clear answer would be.

    `strict` is deliberately NOT part of this. It echoes the mode the call would grade
    under, which is a statement about the request rather than about a result, so it
    stays two-valued.
    """

    out = _unauthenticated_preflight(spec_dir="/tmp/spec", namespace="ns", name="m", target="test")

    assert out.module_level_clear is None
    assert out.strict is True


def test_a_card_carries_the_gene_count_that_says_its_gene_list_is_a_sample() -> None:
    """The catalog cuts `genes` to the first few and reports the real total separately.

    We read the list and dropped the total, so a module whose own description names 22
    genes showed three and looked complete — and a caller filtering the returned records
    by `genes` in memory got wrong answers with nothing saying so. Searching BY gene was
    never affected; only the projection was.

    Asserted against a payload shaped like the catalog's, so this fails if the field is
    dropped again rather than only when a live catalog is reachable.
    """

    card = _module_card(
        {
            "namespace": "antonkulaga",
            "name": "aggression_anger_snps",
            "version": "2.1.0",
            "genes": ["ALCAM", "ARL17B", "ARPP21"],
            "gene_count": 22,
        }
    )

    assert card.gene_count == 22
    assert len(card.genes) < card.gene_count, "the fixture should model a truncated list"


def test_a_card_carries_the_subtitle_registry_set_subtitle_sets() -> None:
    """F226: the card had no field for `short_description`, so a search never showed a subtitle.

    The catalog's listing carried it in the same answer; `registry_get_module` showed it.
    """

    assert "short_description" in ModuleCard.model_fields, "the catalog's card names the field"
    subtitle = "Iron overload risk from two common HFE variants"
    card = _module_card(
        {
            "namespace": "test-sheep",
            "name": "test_hfe_hemochromatosis",
            "latest_version": "0.1.0",
            "description": "HFE C282Y and H63D hemochromatosis risk",
            "short_description": subtitle,
        }
    )
    assert card.short_description == subtitle
    assert card.description == "HFE C282Y and H63D hemochromatosis risk"


def test_every_field_of_the_catalogs_card_is_read_or_left_out_with_a_reason() -> None:
    """RM185: registry 0.44 adds `species` to the card. A projection that names its fields
    drops a new one silently, so the card's fields are held to a partition: read, or left out
    with a reason. A new field turns this red until someone decides which."""

    fields = set(ModuleCard.model_fields)
    assert {"namespace", "genome_build", "stats"} <= fields, "the instrument reads the card"
    assert not CARD_FIELDS_READ & set(CARD_FIELDS_LEFT_OUT)
    assert fields == CARD_FIELDS_READ | set(CARD_FIELDS_LEFT_OUT)
    assert all(reason.strip() for reason in CARD_FIELDS_LEFT_OUT.values())


def test_a_card_says_which_genome_build_the_module_states() -> None:
    """A module for a dog states `ROS_Cfam_1.0`; dropping the build made every card read as
    human by default."""

    dog = _module_card(
        {"namespace": "test-sheep", "name": "test_dog_build", "genome_build": "ROS_Cfam_1.0"}
    )
    assert dog.genome_build == "ROS_Cfam_1.0"
    assert _module_card({"namespace": "test-sheep", "name": "test_no_build"}).genome_build is None


def test_a_card_says_which_organism_and_how_the_catalog_knows() -> None:
    """Registry 0.44's card carries `species` as `module_species` reads it. A null taxon with
    `source: unknown` means "match against no genome", which a missing block must not imitate:
    an older server's card leaves `species_source` null, not `unknown`."""

    dog = _module_card(
        {
            "namespace": "test-sheep",
            "name": "test_dog_build",
            "genome_build": "ROS_Cfam_1.0",
            "species": {"species": 9615, "name": "Canis lupus familiaris", "source": "stated"},
        }
    )
    assert (dog.species, dog.species_name, dog.species_source) == (
        9615,
        "Canis lupus familiaris",
        "stated",
    )
    unknown = _module_card(
        {"namespace": "test-sheep", "name": "test_odd_build", "species": {"source": "unknown"}}
    )
    assert (unknown.species, unknown.species_source) == (None, "unknown")
    older = _module_card({"namespace": "test-sheep", "name": "test_no_block"})
    assert (older.species, older.species_source) == (None, None)


# --------------------------------------------------------------------------- #
# A listing is narrower than the instance (F14/F20, D15)
# --------------------------------------------------------------------------- #
#: The registry leaves its test/sandbox namespaces out of an unfiltered listing on both
#: instances and counts them in `/health`, which is documented server policy. What was
#: ours was the dead end: `registry_health(target="test")` reporting a populated polygon
#: beside `registry_search(target="test")` answering `total: 0`, with no argument on the
#: tool that could ask the other question and nothing on the result saying one existed.
#: An author who rehearses a publish and searches it back concludes the publish failed.


def test_the_search_tool_can_ask_for_the_namespaces_a_listing_hides() -> None:
    """The two arguments the client has always had and this tool did not pass.

    Asserted against the installed client rather than against a remembered
    signature: `group` and `namespace` are upstream's names for upstream's facets,
    and a rename there must fail here rather than 422 in the field.
    """

    upstream = inspect.signature(RegistryClient.list_modules).parameters
    assert {"group", "namespace"} <= set(upstream)


async def test_registry_search_exposes_group_and_namespace(make_client):
    """A filter the wire supports and the tool does not expose is unreachable."""
    async with make_client() as client:
        schemas = await _schemas(client)

    props = schemas["registry_search"]["properties"]
    for facet in ("group", "namespace"):
        assert facet in props, f"registry_search cannot ask the registry about {facet}"
        assert props[facet].get("default") is None, (
            f"{facet} must default to nothing: inferring group='test' from target='test' would "
            "hide an unprefixed polygon namespace and rebuild this defect one level up"
        )


class _StubClient:
    """Records the query it was asked for and answers with an empty page."""

    def __init__(self, payload: dict) -> None:
        self.payload = payload
        self.seen: dict = {}

    def list_modules(self, **kwargs):
        self.seen = kwargs
        return self.payload


async def test_group_and_namespace_reach_the_registry_query(make_client, monkeypatch):
    """Passed through, under the client's own parameter names.

    `client_for` is patched where `research` bound it — the module holds its own
    reference, so patching `targets` would miss it — and the stub keeps this
    socket-free, which is what lets the ceiling be down for one call.
    """

    stub = _StubClient({"items": [], "total": 0, "page": 1})
    monkeypatch.setattr(research, "client_for", lambda *a, **kw: stub)

    settings = Settings(offline=False, _env_file=None, api_key=None)  # type: ignore[call-arg]
    async with make_client(settings=settings) as client:
        await client.call_tool(
            "registry_search",
            {"target": "test", "group": "test", "namespace": "test-sheep"},
        )

    assert stub.seen.get("group") == "test"
    assert stub.seen.get("namespace") == "test-sheep"


async def test_an_unfiltered_zero_says_which_namespaces_it_left_out(make_client, monkeypatch):
    """The failure an author actually hits: a rehearsal read back as `total: 0`.

    The zero is real for the listing that produced it and says nothing about the
    instance, so the result has to carry the retry rather than leaving the author
    to conclude the publish failed.
    """

    stub = _StubClient({"items": [], "total": 0, "page": 1})
    monkeypatch.setattr(research, "client_for", lambda *a, **kw: stub)

    settings = Settings(offline=False, _env_file=None, api_key=None)  # type: ignore[call-arg]
    async with make_client(settings=settings) as client:
        result = await client.call_tool("registry_search", {"target": "test"})

    payload = result.structured_content or {}
    assert payload["total"] == 0
    note = payload["next_step"]
    assert "test/sandbox" in note, "the zero must name what the listing left out"
    assert 'group="test"' in note, "and name the call that asks the other question"
    assert "not evidence of absence" in note


def test_a_scoped_zero_is_not_blamed_on_the_default_exclusion() -> None:
    """An explicit `namespace` pops the exclusion server-side, so that zero is measured.

    Offering the retry there would be a false explanation for a true zero, which
    is the same defect facing the other way.
    """

    unfiltered = _search_next_step(total=0, group=None, namespace=None)
    scoped = _search_next_step(total=0, group=None, namespace="test-sheep")
    grouped = _search_next_step(total=0, group="test", namespace=None)

    assert 'group="test"' in unfiltered
    assert 'group="test"' not in scoped
    assert 'group="test"' not in grouped


def test_a_non_empty_page_still_says_it_is_not_the_whole_instance() -> None:
    """`total: 7` from a plain listing is as partial as `total: 0` is."""

    note = _search_next_step(total=7, group=None, namespace=None)
    assert "test/sandbox" in note
    assert "no single group lists an instance whole" in note


# --------------------------------------------------------------------------- #
# Registry 0.14: an unclaimed name this surface still cannot claim
# --------------------------------------------------------------------------- #
def test_available_plus_requires_override_is_not_reported_as_a_green_light():
    """`available: true` and "go ahead" are different answers (registry 0.14).

    A `test-`prefixed namespace on production is genuinely unclaimed *and* refused
    there by default. Upstream deliberately did NOT flip `valid` to false — the
    policy moved, so the name really is claimable with the override — which leaves
    the wrapper responsible for not reading `available` alone as permission.
    Confirmed against the live instance while adopting 0.14: production answers
    `available: true, requires_allow_test_data: true` for `test-modules`.
    """

    answer = NamespaceAvailability(
        namespace="test-modules",
        valid=True,
        available=True,
        requires_allow_test_data=True,
        warnings=["starts with 'test-', which this production instance does not accept by default"],
        message=(
            "'test-modules' is unclaimed on production, but a `test-`prefixed name is refused "
            "there by default and this server does not offer the override. Claim it on the "
            'polygon (target="test") instead.'
        ),
    )

    assert answer.available is True
    assert answer.requires_allow_test_data is True
    # The message must not read as permission, and must name the way out.
    assert "polygon" in answer.message
    assert answer.warnings, "the instance's own warning must survive"


def test_an_instance_that_does_not_report_the_override_is_null_not_false():
    """Pre-0.14 said nothing; "did not say" is not "does not require it"."""

    answer = NamespaceAvailability(namespace="my-ns", valid=True, available=True, message="free")

    assert answer.requires_allow_test_data is None
    assert answer.warnings == []


def test_the_prod_refusal_no_longer_claims_the_server_makes_it_impossible():
    """0.14 turned the ban into a default, so the refusal is partly ours now.

    Keeping the refusal is the decision (an agent must not wave an author's data
    onto an immutable registry); claiming the server forbids it outright would be
    a false statement about somebody else's API.
    """
    refusal = prod_refusal("prod", namespace="test-mine")

    assert refusal is not None
    assert "by default" in refusal, "the ban is a default as of 0.14, not an absolute"
    assert "does not offer it" in refusal, "and the remaining refusal is ours — say so"
    assert "polygon" in refusal


# --------------------------------------------------------------------------- #
# amend_readme: the one published-module write that is cheap (F33)
# --------------------------------------------------------------------------- #
async def test_amend_readme_refuses_a_path_masquerading_as_prose(make_client):
    """The one ambiguity worth spending two arguments on.

    Upstream's `amend_readme(readme=...)` disambiguates a path from markdown by
    TYPE, and every MCP argument arrives as a string. Collapsed into one parameter,
    `readme="spec/README.md"` would publish the path *as* the card's prose — quietly,
    and on a module whose whole problem was a card nobody could read.
    """

    async with make_client(offline_settings()) as client:
        args = {"namespace": "ns", "name": "m", "version": "1.0.0"}
        with pytest.raises(ToolError, match="Provide either spec_dir"):
            await client.call_tool("registry_amend_readme", args)
        with pytest.raises(ToolError, match="not both"):
            await client.call_tool(
                "registry_amend_readme",
                {**args, "spec_dir": "/tmp", "readme_text": "# hi"},
            )


async def test_amend_readme_refuses_to_blank_a_card(make_client, tmp_path):
    """Sending empty prose would replace a readme rather than repair one.

    Last-publish-wins is the registry's rule for the field, so an empty body is
    accepted and destroys what was there. The tool is for fixing a blank card, so
    making one is the failure mode to close.
    """

    async with make_client(offline_settings()) as client:
        with pytest.raises(ToolError, match="blank the card"):
            await client.call_tool(
                "registry_amend_readme",
                {"namespace": "ns", "name": "m", "version": "1.0.0", "readme_text": "   \n"},
            )


async def test_amend_readme_names_the_exact_filename_it_reads(make_client, tmp_path):
    """A spec dir with no README.md must say which name the registry reads.

    `MODULE.md` is renamed on upload and anything else is carried-but-never-read, so
    "no readme found" without the exact name is the dead end this message removes.
    """

    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "MODULE.md").write_text("# the old name")

    async with make_client(offline_settings()) as client:
        with pytest.raises(ToolError, match="README.md"):
            await client.call_tool(
                "registry_amend_readme",
                {
                    "namespace": "ns",
                    "name": "m",
                    "version": "1.0.0",
                    "spec_dir": str(spec),
                },
            )


# --------------------------------------------------------------------------- #
# Yank (RM21)
# --------------------------------------------------------------------------- #
async def test_yank_is_gated_and_reversible_and_says_it_repairs_nothing(make_client):
    """The three properties that make yank safe to hand an agent.

    It is a registry write, so it needs a token like every other one. It is
    listed in both directions, because a yank nobody can reverse is a worse
    first move than no yank at all. And its own description must not let an
    agent report it as a fix: the mistake is still published, still fetchable,
    and the corrected module is a separate publish that has not happened yet.
    """
    async with make_client(offline_settings()) as client:
        tools = {t.name: t for t in await client.list_tools()}

        assert {"registry_yank", "registry_unyank"} <= set(tools)
        assert {"registry_yank", "registry_unyank"} <= set(GATED_TOOLS)

        # Without a token it reports rather than raises — an agent that has just
        # found a grave error must not meet a traceback.
        result = await client.call_tool(
            "registry_yank", {"namespace": "ns", "name": "m", "version": "1.0.0"}
        )
        assert result.data.success is False
        assert "registry token" in result.data.message

        described = tools["registry_yank"].description or ""
        assert "not a repair" in described.lower()
        # The content claim is the fact an author is most likely to assume wrong:
        # a yank looks like an undo, and the authored data stays claimed.
        assert "content claim" in described


class _YankStub:
    def __init__(self) -> None:
        self.yanked: list[tuple[str, str, str]] = []

    def yank(self, namespace: str, name: str, version: str) -> None:
        self.yanked.append((namespace, name, version))


async def test_a_yank_does_not_promise_a_previous_version(make_client, monkeypatch, tmp_path):
    """F225: yanking a module's only version said new installs "land on the previous good version".

    There was none: `latest` answered "no published version". The message cannot know which
    case it is without another request, so it names both.
    """

    stub = _YankStub()
    monkeypatch.setattr(registry, "client_for", lambda *a, **kw: stub)
    settings = Settings(offline=False, _env_file=None, test_api_key="mk", workspace=str(tmp_path))  # type: ignore[call-arg]
    args = {"namespace": "test-sheep", "name": "test_hfe_hemochromatosis", "version": "0.1.0"}
    async with make_client(settings=settings) as client:
        result = await client.call_tool("registry_yank", {**args, "target": "test"})

    assert stub.yanked == [("test-sheep", "test_hfe_hemochromatosis", "0.1.0")]
    assert result.data.success is True
    message = result.data.message
    assert "previous good version" not in message
    assert "only one" in message and "no published version" in message
    assert "content claim is NOT released" in message


async def test_yank_defaults_to_the_polygon_like_every_other_write(make_client):
    """Production is where a yank matters and still not where it points by default.

    An unaimed yank that silently delisted a production version would be the
    same class of mistake the tool exists to recover from.
    """
    async with make_client(offline_settings()) as client:
        schemas = {t.name: t.input_schema for t in await client.list_tools()}
        for name in ("registry_yank", "registry_unyank"):
            assert schemas[name]["properties"]["target"]["default"] == "test"


# --------------------------------------------------------------------------- #
# A healthy instance that refuses every write (0.7 preview)
# --------------------------------------------------------------------------- #
#: Measured 2026-09-03 against both live instances while running format 0.7.0:
#: `/api/v1/version` answers `format: 0.6.1` on prod and polygon alike, so
#: `registry_check` and `registry_validate` come back `HTTP 409: just-dna-format
#: contract mismatch` while `registry_health`, `registry_search`, `registry_whoami`
#: and `registry_get_module` all answer normally. Upstream's guard is deliberate and
#: its message is good; what was ours is that the one tool an author runs to ask "can
#: I work with this instance" reported `status: ok`, `mode_matches_target: true` and
#: nothing else, because it read `/health` and never `/version`.


class _StubVersion:
    def __init__(self, fmt: str) -> None:
        self.api = "v1"
        self.format = fmt
        self.compiler = fmt
        self.mode = "test"
        self.registry = "0.18.2"


class _StubHealthClient:
    """Answers `/health` and `/version` the way a lagging deployment does."""

    def __init__(self, server_format: str, client_format: str) -> None:
        self._server = _StubVersion(server_format)
        self.local_version = _StubVersion(client_format)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def health(self):
        return {"status": "ok", "version": "0.18.2", "mode": "test", "catalog": {"modules": 17}}

    def server_version(self):
        return self._server

    def groups(self):
        return _UnknownGroupClient().groups()


async def _health_against(make_client, monkeypatch, *, server: str, client: str):
    stub = _StubHealthClient(server, client)
    monkeypatch.setattr(research, "client_for", lambda *a, **kw: stub)
    settings = Settings(offline=False, _env_file=None, api_key=None)  # type: ignore[call-arg]
    async with make_client(settings=settings) as connected:
        result = await connected.call_tool("registry_health", {"target": "test"})
    return result.data


async def test_health_reports_a_contract_mismatch_a_green_status_would_hide(
    make_client, monkeypatch
):
    """`status: ok` and `mode_matches_target: true` while every write is dead."""
    health = await _health_against(make_client, monkeypatch, server="0.6.1", client="0.7.0")

    assert health.status == "ok", "the instance really is up — that is the trap"
    assert health.mode_matches_target is True
    assert health.contract_compatible is False
    assert health.server_format == "0.6.1"
    assert health.client_format == "0.7.0"
    # The verdict has to be readable without decoding two version strings, and it
    # has to name what stops working — an author told only "mismatch" retries.
    assert "CONTRACT DOES NOT MATCH" in health.message
    assert "publish" in health.message and "409" in health.message


async def test_health_lists_the_groups_a_search_takes(make_client, monkeypatch):
    """RM172's "or asked for" half (RM178): the instance's groups without a refused search."""
    health = await _health_against(make_client, monkeypatch, server="0.7.0", client="0.7.0")
    assert [(g.key, g.description) for g in health.groups] == [
        (g["key"], g["description"]) for g in _UnknownGroupClient().groups()
    ]


async def test_a_matching_contract_says_so_rather_than_staying_silent(make_client, monkeypatch):
    """True and null are different answers, so the compatible case must assert one."""
    health = await _health_against(make_client, monkeypatch, server="0.7.0", client="0.7.0")

    assert health.contract_compatible is True
    assert health.contract_note is None
    assert "CONTRACT DOES NOT MATCH" not in health.message


# --------------------------------------------------------------------------- #
# F102: a throttled registry write says which budget, and that it is not the module
# --------------------------------------------------------------------------- #
def test_a_rate_limited_dry_run_names_its_bucket_and_the_cheap_preflight() -> None:
    """The server says `rate_limited` for every bucket; the suffix says which one and what to do."""

    note = throttle_note(RegistryError(429, "rate_limited"), "check")
    assert "`enrich`" in note
    assert "registry_validate" in note
    assert "one at a time" in note
    # A publish sits on its own bucket, and the validate remedy does not apply to it.
    publish = throttle_note(RegistryError(429, "rate_limited"), "publish")
    assert "`publish`" in publish and "registry_validate" not in publish


def test_a_busy_dry_run_gate_says_sequential_not_broken() -> None:
    note = throttle_note(RegistryError(503, "enrichment_busy"), "check")
    assert "one dry run at a time" in note
    assert "spends no `enrich` token" in note
    # Registry 0.26.0 answers a throttle with the bucket and a refill-derived wait on the
    # headers, and `RegistryError` keeps both; the server's word beats our endpoint map.
    served = throttle_note(
        RegistryError(
            429, "rate_limited", headers={"X-RateLimit-Bucket": "validate", "Retry-After": "540"}
        ),
        "check",
    )
    assert "`validate`" in served and "`enrich`" not in served
    assert "in about 540s" in served
    # Any other refusal is left to upstream's sentence.
    assert throttle_note(RegistryError(422, "test_data_on_prod"), "publish") == ""
    assert throttle_note(RegistryError(503, "upstream_down"), "check") == ""


def test_a_memory_busy_instance_says_busy_and_when_not_broken() -> None:
    """Registry 0.38.5's `503 spec_memory_busy`: the instance's load, said with its wait."""

    busy = RegistryError(
        503,
        {"error": "spec_memory_busy", "message": "no room"},
        headers={"Retry-After": "20"},
    )
    note = instance_note(busy)
    assert "busy" in note and "after about 20s" in note
    assert "spent no token" in note
    assert "in a little while" in instance_note(RegistryError(503, "spec_memory_busy"))
    # A 503 for a missing lane keeps the routes' own advice.
    assert instance_note(RegistryError(503, "snapshot_unavailable: gnomad")) == ""


def _mismatch(server: str, client: str) -> VersionMismatchError:
    """The refusal as upstream's client raises it: its own sentence, its own `VersionInfo`s."""
    served = VersionInfo(registry="0.42.0", format=server)
    ours = VersionInfo(registry="0.42.0", format=client)
    message = compatibility_error(served, ours)
    assert message is not None, "the producer must call these two incompatible"
    return VersionMismatchError(message, server=served, client=ours)


def test_a_contract_refusal_names_both_versions_and_which_side_moves() -> None:
    """#18: a publish refused for a contract mismatch read like an outage, and was retried for
    an hour. The note now says a retry gets the same answer, names both formats, and says
    whether the plugin or the instance is the one behind."""
    behind = instance_note(_mismatch("0.13.0", "0.12.3"))
    assert "not an outage" in behind
    assert "serves just-dna-format 0.13.0; this plugin runs 0.12.3" in behind
    assert "The plugin is behind: update it to a release on 0.13" in behind
    ahead = instance_note(_mismatch("0.12.3", "0.13.0"))
    assert "The instance is behind" in ahead and "plugin is behind" not in ahead
    # The same sentence relayed as a plain 409 (a route that caught it broadly) reads the same.
    relayed = RegistryError(409, str(_mismatch("0.13.0", "0.12.3").detail))
    assert "The plugin is behind" in instance_note(relayed)
    # Any other 409 is left to upstream's own sentence.
    assert instance_note(RegistryError(409, "duplicate_content")) == ""


def test_a_module_page_is_on_the_instance_its_target_names():
    settings = offline_settings()
    prod = module_page_url("prod", settings, namespace="eric-mods", name="lactose_tolerance")
    test = module_page_url("test", settings, namespace="test-sheep", name="test_lactose")
    assert prod == f"{settings.registry_url.rstrip('/')}/ui/#/m/eric-mods/lactose_tolerance"
    assert test == f"{settings.registry_test_url.rstrip('/')}/ui/#/m/test-sheep/test_lactose"


def test_the_page_route_is_one_the_installed_console_serves():
    """Our literals against the console script the installed registry wheel ships.

    Two producers on different cadences: if the console moves its module route or its
    mount point, every link `registry_publish` hands out goes nowhere, silently.
    """
    static = Path(just_dna_registry.__file__).parent / "ui" / "static"
    script = (static / "app.js").read_text()
    assert "site-packages" in str(static)
    assert "viewModule" in script  # the haystack is the console, not an empty file
    assert f"`{UI_MODULE_ROUTE}${{encodeURIComponent(" in script
    # `mount.py` is read, not imported: it imports fastapi, which a client install lacks.
    assert f'UI_PREFIX: str = "{UI_PREFIX}"' in (static.parent / "mount.py").read_text()


class _PublishStub:
    """Answers the three calls `registry_publish` makes, and records the publish kwargs."""

    def __init__(self) -> None:
        self.published: dict = {}

    def is_published(self, spec, *, namespace=None, name=None):
        return []

    def publish(self, namespace, name, version, spec_dir, **kwargs):
        self.published = {"spec_dir": spec_dir, **kwargs}
        return None

    def get_module(self, namespace, name):
        return {}


@pytest.mark.parametrize("pack", [False, True])
async def test_pack_reaches_the_registry_client(make_client, monkeypatch, tmp_path, pack):
    """Registry 0.27.0's archive upload (their S25) is passed through, and stays off unasked.

    The default matters as much as the pass-through: an instance older than 0.27
    refuses the archive part, so `pack` must never be sent unless the caller chose it.
    """

    spec = tmp_path / "fto_bmi"
    shutil.copytree(Path(__file__).parent.parent / "assets" / "fto_bmi", spec)
    stub = _PublishStub()
    monkeypatch.setattr(registry, "client_for", lambda *a, **kw: stub)

    settings = Settings(offline=False, _env_file=None, test_api_key="mk", workspace=str(tmp_path))  # type: ignore[call-arg]
    args: dict[str, object] = {
        "namespace": "test-sheep",
        "name": "fto_bmi",
        "version": "1.0.0",
        "spec_dir": str(spec),
        "target": "test",
    }
    if pack:
        args["pack"] = True
    async with make_client(settings=settings) as client:
        await client.call_tool("registry_publish", args)

    assert stub.published["spec_dir"] == spec, "the publish was never reached"
    assert stub.published["pack"] is pack


class _OwnerStub(_PublishStub):
    """A publish answering a real `ModuleManifest`, then a card read naming an owner or failing."""

    def __init__(self, stamped: str | None, card: object) -> None:
        super().__init__()
        self.stamped = stamped
        self.card = card
        self.card_reads = 0

    def publish(self, namespace, name, version, spec_dir, **kwargs):
        super().publish(namespace, name, version, spec_dir, **kwargs)
        # The real model, built without its display and artifact blocks; `owner` sits at
        # this level, as on the live polygon's manifest for test-sheep/test_longevitymap
        # (2026-12-15), and `Identity` has no such field.
        assert "owner" in ModuleManifest.model_fields
        assert "owner" not in Identity.model_fields
        identity = Identity(
            namespace=namespace,
            name=name,
            version=version,
            canonical_id=f"{namespace}/{name}@{version}",
        )
        return ModuleManifest.model_construct(identity=identity, owner=self.stamped)

    def get_module(self, namespace, name):
        self.card_reads += 1
        if isinstance(self.card, Exception):
            raise self.card
        return self.card


@pytest.mark.parametrize(
    ("stamped", "card", "owner", "reads"),
    [
        ("sheep", just_dna_registry.RegistryError(503, "never asked"), "sheep", 0),
        (None, {"namespace": "test-sheep", "name": "fto_bmi", "owner": "sheep"}, "sheep", 1),
        (None, just_dna_registry.RegistryError(503, "maintenance"), None, 1),
    ],
)
async def test_the_receipt_names_the_owner_the_registry_stamped(
    make_client, monkeypatch, tmp_path, stamped, card, owner, reads
):
    """F22: the receipt read `identity.owner`, which format's `Identity` lacks, so null every time.

    The server stamps `ModuleManifest.owner`, the namespace's owner (an org's for an org
    namespace, so not the publishing account). An answer naming none costs one card read; a
    failed read must not fail a publish that already happened: null, and the message says why.
    """

    spec = tmp_path / "fto_bmi"
    shutil.copytree(Path(__file__).parent.parent / "assets" / "fto_bmi", spec)
    # The asset carries F22's own receipt (owner null) for this version and target; a
    # prior receipt is kept, never replaced, so this publish starts from none.
    (spec / registry.RECEIPTS_FILE).unlink()
    stub = _OwnerStub(stamped, card)
    monkeypatch.setattr(registry, "client_for", lambda *a, **kw: stub)
    settings = Settings(offline=False, _env_file=None, test_api_key="mk", workspace=str(tmp_path))  # type: ignore[call-arg]
    args = {
        "namespace": "test-sheep",
        "name": "fto_bmi",
        "version": "1.0.0",
        "spec_dir": str(spec),
        "target": "test",
    }
    async with make_client(settings=settings) as client:
        payload = (await client.call_tool("registry_publish", args)).structured_content

    assert payload["success"] is True, payload["message"]
    assert stub.published["spec_dir"] == spec, "the publish was never reached"
    stored = json.loads((spec / registry.RECEIPTS_FILE).read_text())
    assert [r["owner"] for r in stored] == [owner]
    assert payload["data"]["owner"] == owner
    assert ("owner is null" in payload["message"]) is (owner is None)
    assert stub.card_reads == reads


@pytest.mark.parametrize(
    ("name", "version", "named"),
    [
        ("fto_bmi", "0.1.0", "version"),  # F158's case: the spec says 1.0.0
        ("test_fto_bmi", "1.0.0", "name"),  # F160: the registry refuses the prefix too (422)
        ("other_module", "1.0.0", "name"),
    ],
)
async def test_a_spec_naming_another_module_is_not_published(
    make_client, monkeypatch, tmp_path, name, version, named
):
    """F158: the registry publishes under the call's identity and ships the spec as written.

    `assets/fto_bmi` says `name: fto_bmi`, `version: '1.0.0'`. Any other name or version would hand
    the next downloader a spec naming another module or version, and the registry refuses a name
    that differs, the `test_` rehearsal prefix included (F160: `422 name_mismatch` on the polygon).
    """

    spec = tmp_path / "fto_bmi"
    shutil.copytree(Path(__file__).parent.parent / "assets" / "fto_bmi", spec)
    stub = _PublishStub()
    monkeypatch.setattr(registry, "client_for", lambda *a, **kw: stub)
    settings = Settings(offline=False, _env_file=None, test_api_key="mk", workspace=str(tmp_path))  # type: ignore[call-arg]
    args = {
        "namespace": "test-sheep",
        "name": name,
        "version": version,
        "spec_dir": str(spec),
        "target": "test",
    }
    async with make_client(settings=settings) as client:
        payload = (await client.call_tool("registry_publish", args)).structured_content

    assert payload["success"] is False
    assert stub.published == {}, "the publish was reached"
    assert [d.split(":", 1)[0] for d in payload["data"]["disagree"]] == [named]
    assert "module_spec.yaml" in payload["message"]


class _RenameStub:
    """Records what `registry_rename_namespace` asked of the registry client."""

    def __init__(self, refuse: Exception | None = None) -> None:
        self.calls: list[tuple[str, str, bool]] = []
        self.refuse = refuse

    def rename_namespace(self, namespace, name, *, dry_run=True, allow_test_data=False):
        self.calls.append((namespace, name, dry_run))
        if self.refuse is not None:
            raise self.refuse
        return {"namespace": namespace, "name": name, "applied": not dry_run, "modules": []}


@pytest.mark.parametrize("dry_run", [None, False])
async def test_a_namespace_rename_is_a_dry_run_unless_asked(
    make_client, monkeypatch, tmp_path, dry_run
):
    """Registry 0.29's rename, wrapped with upstream's own default: nothing moves unasked."""

    stub = _RenameStub()
    monkeypatch.setattr(registry, "client_for", lambda *a, **kw: stub)
    settings = Settings(offline=False, _env_file=None, test_api_key="mk", workspace=str(tmp_path))  # type: ignore[call-arg]
    args: dict[str, object] = {"namespace": "test-sheep", "new_name": "test-winternewt"}
    if dry_run is not None:
        args["dry_run"] = dry_run
    async with make_client(settings=settings) as client:
        payload = (await client.call_tool("registry_rename_namespace", args)).structured_content

    expected_dry = dry_run is None
    assert stub.calls == [("test-sheep", "test-winternewt", expected_dry)]
    assert payload["success"] is True
    assert payload["data"]["report"]["applied"] is (not expected_dry)
    assert ("nothing changed" in payload["message"]) is expected_dry


@pytest.mark.parametrize(
    ("old", "new", "said"),
    [
        ("sheep", "test-sheep", "delete it with every module in it"),
        ("test-sheep", "sheep", "no longer collects"),
        ("test-sheep", "test-winternewt", None),
        ("sheep", "winternewt", None),
    ],
)
async def test_a_namespace_rename_across_the_test_line_says_what_the_sweep_does(
    make_client, monkeypatch, tmp_path, old, new, said
):
    """F343, the namespace half: each direction changes what `purge-test-data` reaches."""
    monkeypatch.setattr(registry, "client_for", lambda *a, **kw: _RenameStub())
    settings = Settings(offline=False, _env_file=None, test_api_key="mk", workspace=str(tmp_path))  # type: ignore[call-arg]
    async with make_client(settings=settings) as client:
        payload = (
            await client.call_tool("registry_rename_namespace", {"namespace": old, "new_name": new})
        ).structured_content
    assert payload["success"] is True and "nothing changed" in payload["message"]
    if said is None:
        assert "purge-test-data" not in payload["message"]
    else:
        assert said in payload["message"]


async def test_a_refused_rename_keeps_the_registrys_reason(make_client, monkeypatch, tmp_path):
    stub = _RenameStub(refuse=just_dna_registry.RegistryError(403, "not the namespace owner"))
    monkeypatch.setattr(registry, "client_for", lambda *a, **kw: stub)
    settings = Settings(offline=False, _env_file=None, test_api_key="mk", workspace=str(tmp_path))  # type: ignore[call-arg]
    async with make_client(settings=settings) as client:
        payload = (
            await client.call_tool(
                "registry_rename_namespace",
                {"namespace": "test-sheep", "new_name": "test-winternewt", "dry_run": False},
            )
        ).structured_content
    assert payload["success"] is False
    assert "not the namespace owner" in payload["message"]


def _held_as(canonical: str):
    module, version = canonical.split("@")
    namespace, name = module.split("/")
    return VersionRef(namespace=namespace, name=name, version=version, yanked=False)


def test_this_modules_own_earlier_version_does_not_block() -> None:
    """F257: `blocking` said "a publish would 409" beside `module_level_clear: true`.

    The shape is the polygon's answer for the HFE rehearsal under its own name
    (`assets/publish_review_pass_refused`): listed in `published_as`, not elsewhere.
    """
    out = _project(_Validation(published_as=[_held_as("test-ns/m@0.1.1")]))

    assert out.module_level_clear is True
    assert [v.canonical_id for v in out.published_as] == ["test-ns/m@0.1.1"]
    assert out.blocking == [] and out.published_elsewhere == []
    assert "test-ns/m@0.1.1" in " ".join(out.non_blocking)


class _HeldStub(_PublishStub):
    """Rows the registry already holds, filtered by the installed client's own `is_published`."""

    def __init__(self, held: list) -> None:
        super().__init__()
        self.held = held

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return None

    def assert_compatible(self):
        return None

    def content_signature(self, spec_dir):
        return "sig"

    def lookup_by_signature(self, signature):
        return self.held

    def is_published(self, spec, *, namespace=None, name=None):
        return just_dna_registry.RegistryClient.is_published(
            self,  # type: ignore[arg-type]
            spec,
            namespace=namespace,
            name=name,
        )


@pytest.mark.parametrize(
    ("target", "namespace", "held", "published"),
    [
        ("prod", "sheep", "sheep/fto_bmi@0.9.0", True),  # a review pass
        ("test", "test-sheep", "test-sheep/fto_bmi@0.9.0", True),
        ("prod", "sheep", "sheep/other_name@1.0.0", False),  # a second name, permanent
        ("test", "test-sheep", "test-other/fto_bmi@1.0.0", True),  # the polygon's gate decides
    ],
)
async def test_a_review_pass_reaches_the_registry(
    make_client, monkeypatch, tmp_path, target, namespace, held, published
):
    """F257: any hit stopped the publish, the module's own earlier version included."""

    spec = tmp_path / "fto_bmi"
    shutil.copytree(Path(__file__).parent.parent / "assets" / "fto_bmi", spec)
    stub = _HeldStub([_held_as(held)])
    monkeypatch.setattr(registry, "client_for", lambda *a, **kw: stub)
    keys = {"api_key": "mk", "test_api_key": "mk"}
    settings = Settings(offline=False, _env_file=None, workspace=str(tmp_path), **keys)  # type: ignore[call-arg]
    args = {
        "namespace": namespace,
        "name": "fto_bmi",
        "version": "1.0.0",
        "spec_dir": str(spec),
        "target": target,
    }
    async with make_client(settings=settings) as client:
        payload = (await client.call_tool("registry_publish", args)).structured_content

    assert payload["success"] is published, payload["message"]
    assert bool(stub.published) is published
    own = held.startswith(f"{namespace}/fto_bmi@")
    assert (held in payload["message"]) is not own


@pytest.mark.parametrize(
    ("target", "held", "named", "free"),
    [
        ("prod", [], False, True),
        ("prod", ["sheep/fto_bmi@0.9.0"], False, None),  # whose question is not known
        ("prod", ["sheep/fto_bmi@0.9.0"], True, True),
        ("prod", ["sheep/other_name@1.0.0"], True, False),
        ("test", ["sheep/other_name@1.0.0"], True, None),  # whose account is not known
    ],
)
async def test_free_to_publish_is_null_where_the_lookup_cannot_say(
    make_client, monkeypatch, target, held, named, free
):
    stub = _HeldStub([_held_as(h) for h in held])
    monkeypatch.setattr(research, "client_for", lambda *a, **kw: stub)
    args = {"target": target, "signature": "sig"}
    if named:
        args |= {"namespace": "sheep", "name": "fto_bmi"}
    settings = Settings(offline=False, _env_file=None)  # type: ignore[call-arg]
    async with make_client(settings=settings) as client:
        payload = (await client.call_tool("registry_is_published", args)).structured_content

    assert payload["free_to_publish"] is free
    assert [v["canonical_id"] for v in payload["published_as"]] == held


class _UnknownGroupClient:
    """Refuses the listing as the registry does an unknown group, and lists its groups."""

    def list_modules(self, **kwargs):
        raise RegistryError(422, "unknown group")

    def groups(self):
        return [
            {"key": "all", "label": "All", "description": "Everything published."},
            {"key": "curated", "label": "Curated", "description": "Has a highlighted review."},
        ]


async def test_an_unknown_group_is_refused_with_the_groups_the_instance_defines(
    make_client, monkeypatch
):
    """RM172: the vocabulary is the instance's (`GET /modules/groups`), read when it matters."""

    monkeypatch.setattr(research, "client_for", lambda *a, **kw: _UnknownGroupClient())

    settings = Settings(offline=False, _env_file=None, api_key=None)  # type: ignore[call-arg]
    async with make_client(settings=settings) as client:
        result = await client.call_tool(
            "registry_search", {"target": "prod", "group": "featurd"}, raise_on_error=False
        )

    assert result.is_error
    text = result.content[0].text  # type: ignore[union-attr]
    assert "422" in text
    assert "`all` (Everything published)" in text
    assert "`curated`" in text


class _NotesStub(_PublishStub):
    """A publish answering registry 0.45's `PublishedManifest`, with or without its notes."""

    def __init__(self, notes: list[str] | None) -> None:
        super().__init__()
        self.notes = notes

    def publish(self, namespace, name, version, spec_dir, **kwargs):
        super().publish(namespace, name, version, spec_dir, **kwargs)
        identity = Identity(
            namespace=namespace,
            name=name,
            version=version,
            canonical_id=f"{namespace}/{name}@{version}",
        )
        return PublishedManifest.model_construct(
            identity=identity, owner="sheep", publish_notes=self.notes
        )


@pytest.mark.parametrize(
    "notes", [["enrichment: rs9939609 reference allele does not match the build"], None]
)
async def test_publish_notes_reach_the_result_and_stay_out_of_the_receipt(
    make_client, monkeypatch, tmp_path, notes
):
    """Registry 0.45: `publish_notes` says what a publish rewrote, found or could not check.
    It is not part of the manifest, so the receipt never holds it; `None` stays not known."""
    assert PublishedManifest.model_fields["publish_notes"].exclude is True
    spec = tmp_path / "fto_bmi"
    shutil.copytree(Path(__file__).parent.parent / "assets" / "fto_bmi", spec)
    (spec / registry.RECEIPTS_FILE).unlink()
    stub = _NotesStub(notes)
    monkeypatch.setattr(registry, "client_for", lambda *a, **kw: stub)
    settings = Settings(offline=False, _env_file=None, test_api_key="mk", workspace=str(tmp_path))  # type: ignore[call-arg]
    args = {
        "namespace": "test-sheep",
        "name": "fto_bmi",
        "version": "1.0.0",
        "spec_dir": str(spec),
        "target": "test",
    }
    async with make_client(settings=settings) as client:
        payload = (await client.call_tool("registry_publish", args)).structured_content
    assert payload["success"] is True, payload["message"]
    assert payload["data"]["publish_notes"] == notes
    assert ("`publish_notes`" in payload["message"]) is bool(notes)
    stored = (spec / registry.RECEIPTS_FILE).read_text()
    assert "fto_bmi" in stored and "publish_notes" not in stored
