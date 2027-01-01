"""This machine's memory: saved registry accounts, the todo list, and the backups behind both.

Every test runs against the per-test config directory the autouse fixture sets, so nothing
here can touch the developer's real `state.json`. The network is stubbed at `client_for`,
the one construction point for a registry client.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx
import pytest
from conftest import offline_settings
from fastmcp.exceptions import ToolError
from just_dna_registry import RegistryError
from just_dna_registry.models.api import NamespaceMembership, WhoAmI

from just_module_creator import accountcheck, auth, localstore, userconfig
from just_module_creator.settings import Settings
from just_module_creator.tools import registry as registry_tools


def _online() -> Settings:
    return Settings(offline=False, _env_file=None)  # type: ignore[call-arg]


def _seed(*accounts: tuple[str, str, str, list[str]]) -> None:
    def _add(state: localstore.State) -> None:
        for target, account, token, namespaces in accounts:
            localstore.save_account(
                state,
                target=target,
                account=account,
                token=token,
                install_id=f"install-{account}",
                namespaces=namespaces,
            )

    localstore.update(_add)


class _Ctx:
    """The one piece of `Context` the resolver reads: a session with nothing stored."""

    async def get_state(self, key: str) -> None:
        return None


# --- backups ----------------------------------------------------------------------------


def test_every_write_is_preceded_by_a_verified_copy_of_what_it_replaces():
    _seed(("test", "sheep", "mk_first_aaaa", ["test-sheep"]))
    before = localstore.state_file().read_bytes()
    _seed(("test", "goat", "mk_second_bbbb", ["test-goat"]))

    copies = sorted((localstore.state_file().parent / userconfig.BACKUP_DIR).glob("state.json.*"))
    assert copies, "no backup was taken"
    assert copies[-1].read_bytes() == before
    assert copies[-1].stat().st_mode & 0o077 == 0


def test_backups_are_kept_to_the_newest_fifty():
    for n in range(userconfig.KEEP_BACKUPS + 6):
        localstore.update(lambda state, n=n: localstore.add_todo(state, f"item {n}", None))
    folder = localstore.state_file().parent / userconfig.BACKUP_DIR
    copies = sorted(folder.glob("state.json.*"))
    assert len(copies) == userconfig.KEEP_BACKUPS
    newest = localstore.State.model_validate_json(copies[-1].read_text())
    assert [t.text for t in newest.todos][-1] == f"item {userconfig.KEEP_BACKUPS + 4}"


def test_a_settings_write_is_backed_up_too():
    userconfig.remember("JMC_USER_EMAIL", "first@example.org", replace=False)
    userconfig.remember("JMC_USER_EMAIL", "second@example.org", replace=True)
    folder = userconfig.config_file().parent / userconfig.BACKUP_DIR
    kept = [p.read_text() for p in folder.glob(".env.*")]
    assert any("first@example.org" in text for text in kept)


# --- choosing a token -------------------------------------------------------------------


def test_a_namespace_picks_the_account_that_owns_it():
    _seed(
        ("test", "sheep", "mk_sheep_aaaa", ["test-sheep"]),
        ("test", "goat", "mk_goat_bbbb", ["test-goat", "test-herd"]),
        ("prod", "goat", "mk_prod_cccc", ["goat"]),
    )
    state = localstore.load()
    assert localstore.pick_token(state, "test", "test-herd") == "mk_goat_bbbb"
    assert localstore.pick_token(state, "test", "test-sheep") == "mk_sheep_aaaa"
    assert localstore.pick_token(state, "test", None) == "mk_sheep_aaaa", "first saved is default"
    assert localstore.pick_token(state, "test", "goat") is None, "never crosses instances"
    assert localstore.pick_token(state, "test", "test-nobody") is None


def test_a_refused_token_is_never_picked_and_an_unanswered_one_still_is():
    _seed(("test", "sheep", "mk_sheep_aaaa", ["test-sheep"]))

    def _mark(status: str):
        def _set(state: localstore.State) -> None:
            state.accounts[0].status = status

        return _set

    localstore.update(_mark("timeout"))
    assert localstore.pick_token(localstore.load(), "test", "test-sheep") == "mk_sheep_aaaa"
    localstore.update(_mark("invalid"))
    assert localstore.pick_token(localstore.load(), "test", "test-sheep") is None


async def test_the_resolver_asks_rather_than_guessing_when_no_saved_account_matches():
    _seed(
        ("test", "sheep", "mk_sheep_aaaa", ["test-sheep"]),
        ("test", "goat", "mk_goat_bbbb", ["test-goat"]),
    )
    settings = offline_settings()
    assert await auth.resolve_api_key(_Ctx(), settings, "test", "test-goat") == "mk_goat_bbbb"  # type: ignore[arg-type]
    assert await auth.resolve_api_key(_Ctx(), settings, "test", "test-elsewhere") is None  # type: ignore[arg-type]

    refusal = auth.unauthenticated_result(settings, "test", "test-elsewhere")
    assert not refusal.success
    assert refusal.data and refusal.data["needs"] == "choose_account"
    assert "sheep" in refusal.message and "goat" in refusal.message
    assert "mk_sheep_aaaa" not in refusal.message, "the listing names accounts, never tokens"
    # Every remedy it names is one the agent can run; none needs a token it cannot see,
    # and `set_default` would not change a namespace pick.
    for remedy in ("registry_claim_namespace", '"refresh"', '"add"'):
        assert remedy in refusal.message, remedy
    assert "set_default" not in refusal.message
    assert "authenticate" not in refusal.message


def test_an_account_shared_namespace_goes_to_the_default_owner():
    _seed(
        ("test", "sheep", "mk_sheep_aaaa", ["test-herd"]),
        ("test", "goat", "mk_goat_bbbb", ["test-herd"]),
    )
    state = localstore.load()
    assert localstore.pick_token(state, "test", "test-herd") == "mk_sheep_aaaa"

    def _swap(state: localstore.State) -> None:
        for a in state.accounts:
            a.default = False

    localstore.update(_swap)
    assert localstore.pick_token(localstore.load(), "test", "test-herd") is None
    refusal = auth.unauthenticated_result(offline_settings(), "test", "test-herd")
    assert "more than one owns" in refusal.message and "set_default" in refusal.message


# --- saving what the registry hands back --------------------------------------------------


class _RegistryStub:
    def __init__(self, **replies) -> None:
        self.replies = replies
        self.tokens: list[str | None] = []
        self.calls: list[tuple] = []

    def __call__(self, target, settings, *, token=None, timeout=None):
        self.tokens.append(token)
        return self

    def __enter__(self):
        return self

    def __exit__(self, *exc) -> None:
        return None

    def register(self, install_id, account):
        return self.replies["register"]

    def claim_namespace(self, namespace, **kwargs):
        return {"namespace": namespace}

    def rename_namespace(self, namespace, name, *, dry_run=True, allow_test_data=False):
        self.calls.append(("rename_namespace", namespace, name, dry_run))
        return {"namespace": namespace, "name": name, "applied": not dry_run, "modules": []}

    def rename_account(self, name, *, dry_run=False, allow_test_data=False):
        self.calls.append(("rename_account", name, dry_run))
        return self.replies["rename_account"](name, dry_run)

    def create_org(self, name):
        self.calls.append(("create_org", name))
        return {"org": name}

    def create_org_namespace(self, org, namespace):
        self.calls.append(("create_org_namespace", org, namespace))
        return {"namespace": namespace, "org": org}

    def server_version(self):
        release = self.replies.get("registry_release", "0.34.4")
        return None if release is None else type("VersionInfo", (), {"registry": release})()

    def rotate_key(self, *, revoke_others=False):
        self.calls.append(("rotate_key", revoke_others))
        return {"token": "mk_sheep_new0", "account": "sheep", "revoked": 1 if revoke_others else 0}

    def whoami(self):
        reply = self.replies["whoami"]
        if isinstance(reply, BaseException):
            raise reply
        return reply


async def test_registering_saves_the_account_its_install_id_and_namespaces(
    make_client, monkeypatch
):
    stub = _RegistryStub(
        register={"token": "mk_minted_9999", "account": "sheep", "namespaces": ["test-sheep"]}
    )
    monkeypatch.setattr(auth, "client_for", stub)
    async with make_client(settings=_online()) as client:
        result = await client.call_tool(
            "registry_register",
            {"account": "sheep", "target": "test", "install_id": "a1b2c3d4e5f6"},
        )

    saved = localstore.load().accounts
    assert [(a.account, a.token, a.install_id, a.namespaces) for a in saved] == [
        ("sheep", "mk_minted_9999", "a1b2c3d4e5f6", ["test-sheep"])
    ]
    assert saved[0].default and saved[0].status == "valid"
    assert "Saved on this machine" in str(result.structured_content)


async def test_a_later_register_reuses_the_saved_install_id():
    _seed(("prod", "sheep", "mk_prod_aaaa", ["sheep"]))
    resolved, origin = auth.resolve_install_id(None, offline_settings())
    assert (resolved, origin) == ("install-sheep", "saved account")


async def _register_with(make_client, monkeypatch, settings: Settings, **args) -> dict:
    stub = _RegistryStub(
        register={"token": "mk_minted_9999", "account": "sheep", "namespaces": ["test-sheep"]}
    )
    monkeypatch.setattr(auth, "client_for", stub)
    monkeypatch.setattr(auth, "generate_install_id", lambda *_: "ground-fresh-0001")
    async with make_client(settings=settings) as client:
        result = await client.call_tool(
            "registry_register", {"account": "sheep", "target": "test", **args}
        )
    return result.structured_content


@pytest.mark.parametrize(("account", "swept"), [("test-sheep", True), ("sheep", False)])
async def test_registering_a_test_handle_says_the_sweep_deletes_the_account(
    make_client, monkeypatch, account, swept
):
    """F343: the polygon registers it with no warning."""
    stub = _RegistryStub(register={"token": "mk_minted_9999", "account": account, "namespaces": []})
    monkeypatch.setattr(auth, "client_for", stub)
    async with make_client(settings=_online()) as client:
        made = (
            await client.call_tool(
                "registry_register",
                {"account": account, "target": "test", "install_id": "a1b2c3d4e5f6"},
            )
        ).structured_content
    assert "Saved on this machine" in str(made)
    assert ("delete this account itself" in str(made)) is swept


async def test_a_reused_install_id_is_named_by_origin_and_not_echoed(make_client, monkeypatch):
    """F126: the environment's or the saved account's install-id is an existing secret;
    the result says where it came from and leaves the value out of the transcript."""
    _seed(("prod", "sheep", "mk_prod_aaaa", ["sheep"]))
    saved = await _register_with(make_client, monkeypatch, _online())
    assert saved["install_id_origin"] == "saved account"
    assert saved["install_id"] is None
    assert "install-sheep" not in str(saved)

    settings = _online()
    settings.install_id = "envinstall01"
    env = await _register_with(make_client, monkeypatch, settings)
    assert env["install_id_origin"] == "environment"
    assert env["install_id"] is None
    assert "envinstall01" not in str(env)
    # Not echoed is not lost: the account still saves the id it registered with.
    assert {a.install_id for a in localstore.load().accounts} >= {"envinstall01"}


async def test_a_ground_or_passed_install_id_is_returned(make_client, monkeypatch):
    ground = await _register_with(make_client, monkeypatch, _online())
    assert (ground["install_id_origin"], ground["install_id"]) == (
        "generated",
        "ground-fresh-0001",
    )
    passed = await _register_with(make_client, monkeypatch, _online(), install_id="a1b2c3d4e5f6")
    assert (passed["install_id_origin"], passed["install_id"]) == ("argument", "a1b2c3d4e5f6")


async def test_the_register_description_names_the_order_an_install_id_is_taken_in(make_client):
    """F126: it said an omitted install-id is ground, and that calling again without one
    makes a different account; both were false on any machine that had registered."""
    async with make_client(settings=_online()) as client:
        tools = {t.name: t for t in await client.list_tools()}
    text = " ".join((tools["registry_register"].description or "").split())
    assert "JMC_INSTALL_ID" in text
    assert "else from the account saved on this machine" in text
    assert "omitting `install_id` grinds one for you" not in text
    assert "silently creates a different account" not in text


async def test_a_claimed_namespace_is_recorded_on_the_account_that_claimed_it(
    make_client, monkeypatch
):
    _seed(("test", "sheep", "mk_sheep_aaaa", ["test-sheep"]))
    stub = _RegistryStub()
    monkeypatch.setattr(registry_tools, "client_for", stub)
    async with make_client(settings=_online()) as client:
        await client.call_tool(
            "registry_claim_namespace", {"namespace": "test-flock", "target": "test"}
        )

    assert stub.tokens == ["mk_sheep_aaaa"], "the default account made the claim"
    assert localstore.load().accounts[0].namespaces == ["test-flock", "test-sheep"]
    assert localstore.pick_token(localstore.load(), "test", "test-flock") == "mk_sheep_aaaa"


#: The polygon's own reply to a dry-run handle rename (assets/registry_replies/README.md).
REPLIES = Path(__file__).parent.parent / "assets" / "registry_replies"
DRY_RENAME = json.loads((REPLIES / "rename_account_dry_run.json").read_text())


def _account_rename(name: str, dry_run: bool) -> dict:
    """The captured reply, for the name asked. Applied, it is not captured: `applied` and
    `namespaces_renamed` follow `AccountRename`'s documented fields (`old -> new`)."""
    reply = {**DRY_RENAME, "name": name, "applied": not dry_run}
    if not dry_run:
        reply["namespaces_renamed"] = [f"{DRY_RENAME['account']} -> {name}"]
    return reply


async def test_an_account_rename_is_a_dry_run_unless_asked_and_a_dry_run_records_nothing(
    make_client, monkeypatch
):
    """Upstream's `rename_account` applies by default; ours does not."""
    assert DRY_RENAME["account"] == "sheep" and DRY_RENAME["applied"] is False
    _seed(("test", "sheep", "mk_sheep_aaaa", ["sheep", "test-sheep"]))
    stub = _RegistryStub(rename_account=_account_rename)
    monkeypatch.setattr(registry_tools, "client_for", stub)
    async with make_client(settings=_online()) as client:
        payload = (
            await client.call_tool("registry_rename_account", {"new_name": "sheep-dryrun"})
        ).structured_content

    assert stub.calls == [("rename_account", "sheep-dryrun", True)]
    assert payload["success"] is True and "nothing changed" in payload["message"]
    assert payload["data"]["report"]["versions"] == DRY_RENAME["versions"]
    saved = localstore.load().accounts[0]
    assert (saved.account, saved.namespaces) == ("sheep", ["sheep", "test-sheep"])


@pytest.mark.parametrize("dry_run", [True, False])
@pytest.mark.parametrize(("new_name", "swept"), [("test-sheepdog", True), ("sheepdog", False)])
async def test_a_rename_to_a_test_handle_says_the_sweep_deletes_the_account(
    make_client, monkeypatch, new_name, swept, dry_run
):
    """F343: the registry's own reply carries `warnings: []` for either name on the polygon."""
    assert DRY_RENAME["warnings"] == []
    _seed(("test", "sheep", "mk_sheep_aaaa", ["sheep", "test-sheep"]))
    monkeypatch.setattr(registry_tools, "client_for", _RegistryStub(rename_account=_account_rename))
    async with make_client(settings=_online()) as client:
        payload = (
            await client.call_tool(
                "registry_rename_account", {"new_name": new_name, "dry_run": dry_run}
            )
        ).structured_content

    message = payload["message"]
    assert payload["success"] is True and ("nothing changed" in message) is dry_run
    assert ("delete this account itself" in message) is swept
    # The applied reply also renames the namespace `sheep`, which goes with every module in it.
    assert ("delete it with every module in it" in message) is (swept and not dry_run)


async def test_an_applied_account_rename_moves_the_saved_handle_and_its_namespace(
    make_client, monkeypatch
):
    _seed(("test", "sheep", "mk_sheep_aaaa", ["sheep", "test-sheep"]))
    stub = _RegistryStub(rename_account=_account_rename)
    monkeypatch.setattr(registry_tools, "client_for", stub)
    async with make_client(settings=_online()) as client:
        payload = (
            await client.call_tool("registry_rename_account", {"new_name": "ewe", "dry_run": False})
        ).structured_content

    assert stub.calls == [("rename_account", "ewe", False)]
    assert payload["success"] is True and "Renamed sheep to ewe" in payload["message"]
    saved = localstore.load().accounts[0]
    assert (saved.account, saved.namespaces) == ("ewe", ["ewe", "test-sheep"])
    state = localstore.load()
    assert localstore.pick_token(state, "test", "ewe") == "mk_sheep_aaaa"
    assert localstore.pick_token(state, "test", "sheep") is None, "the old name is an alias now"


async def test_a_renamed_namespace_this_server_cannot_read_is_said_not_dropped(
    make_client, monkeypatch
):
    _seed(("test", "sheep", "mk_sheep_aaaa", ["sheep", "test-sheep"]))

    def _odd(name: str, dry_run: bool) -> dict:
        return {**_account_rename(name, dry_run), "namespaces_renamed": ["sheep => ewe"]}

    monkeypatch.setattr(registry_tools, "client_for", _RegistryStub(rename_account=_odd))
    async with make_client(settings=_online()) as client:
        payload = (
            await client.call_tool("registry_rename_account", {"new_name": "ewe", "dry_run": False})
        ).structured_content

    assert payload["success"] is True
    assert "could not read: sheep => ewe" in payload["message"]
    assert localstore.load().accounts[0].account == "ewe"


async def test_an_applied_namespace_rename_moves_the_saved_namespace(make_client, monkeypatch):
    """Before this, the saved account kept the old name, so a publish to the new one found
    no owner token and refused."""
    _seed(("test", "sheep", "mk_sheep_aaaa", ["test-sheep"]))
    stub = _RegistryStub()
    monkeypatch.setattr(registry_tools, "client_for", stub)
    async with make_client(settings=_online()) as client:
        for dry_run in (True, False):
            await client.call_tool(
                "registry_rename_namespace",
                {"namespace": "test-sheep", "new_name": "test-flock", "dry_run": dry_run},
            )
            if dry_run:
                assert localstore.load().accounts[0].namespaces == ["test-sheep"]

    assert localstore.load().accounts[0].namespaces == ["test-flock"]
    assert localstore.pick_token(localstore.load(), "test", "test-flock") == "mk_sheep_aaaa"


async def test_an_org_namespace_is_recorded_and_kept_at_refresh(make_client, monkeypatch):
    _seed(("test", "sheep", "mk_sheep_aaaa", ["test-sheep"]))
    stub = _RegistryStub()
    monkeypatch.setattr(registry_tools, "client_for", stub)
    async with make_client(settings=_online()) as client:
        org = (
            await client.call_tool("registry_create_org", {"name": "test-herd"})
        ).structured_content
        claim = (
            await client.call_tool(
                "registry_create_org_namespace", {"org": "test-herd", "namespace": "test-herd-ns"}
            )
        ).structured_content

    assert stub.calls == [
        ("create_org", "test-herd"),
        ("create_org_namespace", "test-herd", "test-herd-ns"),
    ]
    assert org["success"] is True and claim["success"] is True
    assert localstore.load().accounts[0].namespaces == ["test-herd-ns", "test-sheep"]
    # Registry 0.32 lists it under `member_of`, so the start-up check keeps it (S31): no caveat.
    assert "forgets" not in claim["message"] and "no saved token" not in claim["message"]


def test_the_account_check_keeps_a_namespace_reached_through_an_org() -> None:
    """S31, registry 0.32: `member_of` names what a token reaches without owning it, and every
    registry role carries `publish`, so all of it is selectable alongside what it owns."""

    reply = WhoAmI(
        account="sheep",
        namespaces=["test-sheep"],
        member_of=[
            NamespaceMembership(namespace="test-herd-ns", role="member", via="org:test-herd"),
            NamespaceMembership(namespace="test-shared", role="admin", via="member"),
        ],
    )
    assert accountcheck.publishable(dict(reply)) == ["test-herd-ns", "test-shared", "test-sheep"]
    # A pre-0.32 answer has no `member_of`: what it owns, nothing invented.
    assert accountcheck.publishable({"namespaces": ["test-sheep"]}) == ["test-sheep"]


@pytest.mark.parametrize("name", ["test_sheepfold", "Herd", "a--b", ""])
async def test_an_illegal_org_name_is_refused_with_the_rule_before_any_request(
    make_client, monkeypatch, name
):
    """F339: the server's whole answer is `invalid_org_name`, after a round trip and a token."""
    _seed(("test", "sheep", "mk_sheep_aaaa", ["test-sheep"]))
    stub = _RegistryStub()
    monkeypatch.setattr(registry_tools, "client_for", stub)
    async with make_client(settings=_online()) as client:
        with pytest.raises(ToolError, match="lowercase letters and digits with single hyphens"):
            await client.call_tool("registry_create_org", {"name": name})
    assert stub.calls == [] and stub.tokens == []


@pytest.mark.parametrize(
    ("name", "target", "refused"),
    [("test-herd", "prod", True), ("herd", "prod", False), ("test-herd", "test", False)],
)
async def test_a_test_org_is_refused_for_production_before_any_request(
    make_client, monkeypatch, name, target, refused
):
    """Registry 0.46 (S51) refuses the handle, and no call deletes an organisation an older
    server would create, so ours refuses first on either."""
    _seed((target, "sheep", "mk_sheep_aaaa", ["sheep"]))
    stub = _RegistryStub()
    monkeypatch.setattr(registry_tools, "client_for", stub)
    async with make_client(settings=_online()) as client:
        made = (
            await client.call_tool("registry_create_org", {"name": name, "target": target})
        ).structured_content
    assert made["success"] is not refused
    if refused:
        assert stub.calls == [] and stub.tokens == []
        assert "Nothing was created" in made["message"] and 'target="test"' in made["message"]
        return
    assert stub.calls == [("create_org", name)]
    # F343: on either instance the sweep deletes an organisation spelled so. F344: it is no
    # account and holds no keys, and on the polygon being collected suits a rehearsal.
    swept = name.startswith("test-")
    assert ("delete this organisation" in made["message"]) is swept
    assert ("suits a rehearsal" in made["message"]) is swept
    assert "this account itself" not in made["message"] and "its keys" not in made["message"]


async def test_a_new_test_account_refused_by_production_says_the_way_out(make_client, monkeypatch):
    """Registry 0.46 (S51). The call is sent: a known install-id gets its key back whatever the
    name, and only the server knows which case it is."""
    stub = _RegistryStub()
    asked: list[str] = []

    def refuse(install_id, account):
        asked.append(account)
        raise RegistryError(422, "test_data_on_prod")

    monkeypatch.setattr(stub, "register", refuse)
    monkeypatch.setattr(auth, "client_for", stub)
    async with make_client(settings=_online()) as client:
        result = (
            await client.call_tool(
                "registry_register",
                {"account": "test-sheep", "target": "prod", "install_id": "sheep-install-id"},
            )
        ).structured_content
    assert asked == ["test-sheep"] and result["registered"] is False
    assert 'target="test"' in result["message"] and "gets its key back" in result["message"]
    assert localstore.load().accounts == []


async def test_production_refuses_a_test_org_namespace_before_any_request(make_client, monkeypatch):
    stub = _RegistryStub()
    monkeypatch.setattr(registry_tools, "client_for", stub)
    async with make_client(settings=_online()) as client:
        claim = (
            await client.call_tool(
                "registry_create_org_namespace",
                {"org": "herd", "namespace": "test-herd", "target": "prod"},
            )
        ).structured_content
    assert claim["success"] is False and "Nothing was claimed" in claim["message"]
    assert stub.calls == [] and stub.tokens == []


# --- the check at start ----------------------------------------------------------------


@pytest.mark.parametrize(
    ("reply", "status"),
    [
        ({"account": "sheep", "namespaces": ["test-sheep", "test-new"]}, "valid"),
        (RegistryError(401, "unknown key"), "invalid"),
        (RegistryError(503, "maintenance"), "unreachable"),
        (httpx.ReadTimeout("slow"), "timeout"),
        (httpx.ConnectError("refused"), "unreachable"),
    ],
)
def test_each_saved_token_is_recorded_as_what_the_registry_answered(monkeypatch, reply, status):
    _seed(("test", "sheep", "mk_sheep_aaaa", ["test-sheep"]))
    monkeypatch.setattr(accountcheck, "client_for", _RegistryStub(whoami=reply))

    checks = accountcheck.validate_saved(_online())

    assert [c.status for c in checks] == [status]
    saved = localstore.load().accounts[0]
    assert saved.status == status and saved.status_at is not None
    assert saved.namespaces == (
        ["test-new", "test-sheep"] if status == "valid" else ["test-sheep"]
    ), "only an answer from the registry moves the namespaces"


def test_nothing_is_checked_offline_or_with_nothing_saved():
    assert accountcheck.start_background_validation(_online()) is None
    _seed(("test", "sheep", "mk_sheep_aaaa", ["test-sheep"]))
    assert accountcheck.start_background_validation(offline_settings()) is None


# --- the tools --------------------------------------------------------------------------


async def test_accounts_are_listed_shortened_and_the_default_can_move(make_client):
    _seed(
        ("test", "sheep", "mk_sheep_aaaa", ["test-sheep"]),
        ("test", "goat", "mk_goat_bbbb", ["test-goat"]),
    )
    async with make_client(settings=offline_settings()) as client:
        listed = await client.call_tool("registry_accounts", {})
        moved = await client.call_tool(
            "registry_accounts", {"action": "set_default", "target": "test", "account": "goat"}
        )

    assert "mk_sheep_aaaa" not in str(listed.structured_content)
    defaults = {a["account"]: a["default"] for a in moved.structured_content["accounts"]}
    assert defaults == {"goat": True, "sheep": False}


async def test_forgetting_an_account_leaves_it_in_the_backup(make_client):
    _seed(("test", "sheep", "mk_sheep_aaaa", ["test-sheep"]))
    async with make_client(settings=offline_settings()) as client:
        await client.call_tool(
            "registry_accounts", {"action": "forget", "target": "test", "account": "sheep"}
        )
    assert localstore.load().accounts == []
    folder = localstore.state_file().parent / userconfig.BACKUP_DIR
    assert any("mk_sheep_aaaa" in p.read_text() for p in folder.glob("state.json.*"))


async def test_todos_carry_a_module_close_and_stay(make_client):
    async with make_client(settings=offline_settings()) as client:
        await client.call_tool("todo", {"action": "add", "text": "register on prod"})
        first = await client.call_tool(
            "todo",
            {"action": "add", "text": "decide the rs4988235 weight", "module": "eric-mods/lct"},
        )
        await client.call_tool(
            "todo", {"action": "add", "text": "read PMID 11788828", "module": "eric-mods/lct"}
        )
        record_id = first.structured_content["todos"][0]["id"]
        await client.call_tool("todo", {"action": "done", "id": record_id})
        open_for_module = await client.call_tool("todo", {"module": "eric-mods/lct"})
        everything = await client.call_tool("todo", {"include_done": True})

    texts = [t["text"] for t in open_for_module.structured_content["todos"]]
    assert texts == ["read PMID 11788828"]
    assert open_for_module.structured_content["open_count"] == 1
    assert len(everything.structured_content["todos"]) == 3, "a closed record is kept"


async def test_a_spec_directory_lists_under_any_spelling_of_it(make_client, tmp_path, monkeypatch):
    """F219: a trailing slash, or a relative path, listed nothing for a module with records.

    A resuming agent reads an empty list as nothing pending.
    """
    spec = tmp_path / "htt_cag_repeats"
    spec.mkdir()
    monkeypatch.chdir(tmp_path)
    async with make_client(settings=offline_settings()) as client:
        await client.call_tool(
            "todo", {"action": "add", "text": "split the bands", "module": str(spec)}
        )
        await client.call_tool(
            "todo",
            {"action": "add", "text": "run check_repeat_bands", "module": "htt_cag_repeats/"},
        )
        answers = {
            spelling: (await client.call_tool("todo", {"module": spelling})).structured_content
            for spelling in (str(spec), f"{spec}/", "htt_cag_repeats", "./htt_cag_repeats/")
        }
        other = (await client.call_tool("todo", {"module": "eric-mods/lct"})).structured_content

    for spelling, answer in answers.items():
        assert answer["open_count"] == 2, spelling
    assert other["open_count"] == 0, "a different module still lists nothing"


def _spec(path: Path, name: str) -> Path:
    path.mkdir(parents=True)
    (path / "module_spec.yaml").write_text(f"module:\n  name: {name}\n", encoding="utf-8")
    return path


async def test_a_namespace_name_and_its_spec_directory_point_at_each_other(
    make_client, tmp_path, monkeypatch
):
    """F229, the asset's "Recheck on 0.48.33" table: a record under
    `test-sheep/test_hfe_hemochromatosis` listed nothing under its spec directory
    (`r44_hfe_check`, `module.name: test_hfe_hemochromatosis`) or the bare name, answering
    `todos: []`, `open_count: 0`. The keys stay apart; each now shows the other's records."""
    spec = _spec(tmp_path / "r44_hfe_check", "test_hfe_hemochromatosis")
    monkeypatch.chdir(tmp_path)
    key = "test-sheep/test_hfe_hemochromatosis"
    async with make_client(settings=offline_settings()) as client:
        await client.call_tool("todo", {"action": "add", "text": "free the claim", "module": key})
        by_key = (await client.call_tool("todo", {"module": key})).structured_content
        by_dir = (await client.call_tool("todo", {"module": str(spec)})).structured_content
        by_name = (
            await client.call_tool("todo", {"module": "test_hfe_hemochromatosis"})
        ).structured_content
        await client.call_tool(
            "todo", {"action": "add", "text": "re-derive", "module": "r44_hfe_check/"}
        )
        by_key_again = (await client.call_tool("todo", {"module": key})).structured_content

    assert [t["text"] for t in by_key["todos"]] == ["free the claim"], "the control"
    assert by_key["same_name_elsewhere"] == []
    for answer in (by_dir, by_name):
        assert (answer["todos"], answer["open_count"]) == ([], 0), "two keys, not merged"
        assert [t["module"] for t in answer["same_name_elsewhere"]] == [key]
        assert "same_name_elsewhere" in answer["message"], "an empty list is not nothing pending"
    assert [t["module"] for t in by_key_again["same_name_elsewhere"]] == [str(spec)], (
        "the directory's record, by its module.name"
    )


async def test_a_stored_name_is_not_read_against_the_readers_directory(
    make_client, tmp_path, monkeypatch
):
    """F229: records filed before F219's fix as `longevity_sirt6` from run-a's cwd resolved
    against whichever directory the reader stood in, so a session in run-b listed run-a's
    pending items as its own. The legacy record is written as the old `add` stored it."""
    run_a = _spec(tmp_path / "run-a" / "longevity_sirt6", "longevity_sirt6")
    run_b = _spec(tmp_path / "run-b" / "longevity_sirt6", "longevity_sirt6")
    localstore.update(
        lambda state: localstore.add_todo(state, "settle rs117385980 with VEP", "longevity_sirt6")
    )
    monkeypatch.chdir(run_b.parent)
    async with make_client(settings=offline_settings()) as client:
        await client.call_tool(
            "todo", {"action": "add", "text": "score run b", "module": "longevity_sirt6"}
        )
        answers = [
            (await client.call_tool("todo", {"module": spelling})).structured_content
            for spelling in ("longevity_sirt6", str(run_b))
        ]
        in_a = (await client.call_tool("todo", {"module": str(run_a)})).structured_content

    for answer in answers:
        assert [t["text"] for t in answer["todos"]] == ["score run b"]
        assert [t["text"] for t in answer["same_name_elsewhere"]] == [
            "settle rs117385980 with VEP"
        ], "another run's record is a hint, never this run's"
    assert in_a["open_count"] == 0
    assert {t["text"] for t in in_a["same_name_elsewhere"]} == {
        "settle rs117385980 with VEP",
        "score run b",
    }


async def test_importing_the_env_token_brings_the_env_install_id(make_client, monkeypatch):
    monkeypatch.setattr(
        accountcheck, "client_for", _RegistryStub(whoami={"account": "sheep", "namespaces": []})
    )
    monkeypatch.setattr(
        "just_module_creator.tools.memory.client_for",
        _RegistryStub(whoami={"account": "sheep", "namespaces": ["test-sheep"]}),
    )
    settings = Settings(offline=False, _env_file=None, test_api_key="mk_env_token_7777")  # type: ignore[call-arg]
    settings.install_id = "envinstall01"
    async with make_client(settings=settings) as client:
        await client.call_tool("registry_accounts", {"action": "add", "target": "test"})
        await client.call_tool(
            "registry_accounts", {"action": "add", "target": "test", "token": "mk_other_8888"}
        )

    saved = localstore.load().accounts[0]
    assert (saved.token, saved.install_id) == ("mk_other_8888", "envinstall01"), (
        "an explicit token re-saves the same account and keeps the install-id it already had"
    )


def _env_settings(**fields) -> Settings:
    settings = Settings(offline=False, _env_file=None)  # type: ignore[call-arg]
    for name, value in fields.items():
        setattr(settings, name, value)
    return settings


def test_the_env_token_is_saved_at_start_with_one_request(monkeypatch):
    stub = _RegistryStub(whoami={"account": "sheep", "namespaces": ["test-sheep"]})
    monkeypatch.setattr(accountcheck, "client_for", stub)
    settings = _env_settings(test_api_key="mk_env_token_7777", install_id="envinstall01")

    assert accountcheck.import_env_tokens(settings) == ["sheep@test"]
    assert stub.tokens == ["mk_env_token_7777"], "one whoami answers both status and name"
    saved = localstore.load().accounts[0]
    assert (saved.account, saved.install_id, saved.namespaces, saved.status) == (
        "sheep",
        "envinstall01",
        ["test-sheep"],
        "valid",
    )


def test_a_saved_env_token_only_gains_its_missing_install_id_and_costs_nothing(monkeypatch):
    localstore.update(
        lambda state: localstore.save_account(
            state,
            target="test",
            account="sheep",
            token="mk_env_token_7777",
            install_id=None,
            namespaces=["test-sheep"],
        )
    )
    stub = _RegistryStub()
    monkeypatch.setattr(accountcheck, "client_for", stub)
    settings = _env_settings(test_api_key="mk_env_token_7777", install_id="envinstall01")

    assert accountcheck.import_env_tokens(settings) == ["sheep@test install-id"]
    assert stub.tokens == []
    assert localstore.load().accounts[0].install_id == "envinstall01"


def test_a_token_the_registry_refuses_is_not_imported(monkeypatch):
    monkeypatch.setattr(
        accountcheck, "client_for", _RegistryStub(whoami=RegistryError(401, "unknown key"))
    )
    settings = _env_settings(test_api_key="mk_dead_token_0000")
    assert accountcheck.import_env_tokens(settings) == []
    assert localstore.load().accounts == []


def test_start_skips_a_token_answered_valid_within_the_hour(monkeypatch):
    _seed(("test", "sheep", "mk_sheep_aaaa", ["test-sheep"]))
    stub = _RegistryStub(whoami={"account": "sheep", "namespaces": ["test-sheep"]})
    monkeypatch.setattr(accountcheck, "client_for", stub)

    assert accountcheck.validate_saved(_online(), skip_fresh=True) == []
    assert stub.tokens == []

    def _age(state: localstore.State) -> None:
        state.accounts[0].status_at = (
            datetime.now(UTC) - accountcheck.FRESH_FOR - timedelta(minutes=1)
        ).isoformat()

    localstore.update(_age)
    assert [c.status for c in accountcheck.validate_saved(_online(), skip_fresh=True)] == ["valid"]
    assert [c.status for c in accountcheck.validate_saved(_online())] == ["valid"], (
        "refresh never skips"
    )


# --------------------------------------------------------------------------- #
# Key rotation (registry 0.34.1): the new key replaces the old wherever it was held
# --------------------------------------------------------------------------- #
async def test_a_rotated_key_replaces_the_saved_one_and_is_not_echoed(make_client, monkeypatch):
    """The old key is dead once the registry answers; a saved account left holding it would
    make every next call say "rejected your token"."""
    _seed(("test", "sheep", "mk_sheep_aaaa", ["test-sheep"]))
    stub = _RegistryStub()
    monkeypatch.setattr(registry_tools, "client_for", stub)
    async with make_client(settings=_online()) as client:
        payload = (await client.call_tool("registry_rotate_key", {})).structured_content

    assert stub.tokens == ["mk_sheep_aaaa"] and stub.calls == [("rotate_key", False)]
    assert payload["success"] is True and "read back" in payload["message"]
    assert "token" not in payload["data"], "a saved secret is not written into the transcript"
    assert "mk_sheep_new0" not in payload["message"]
    state = localstore.load()
    assert localstore.pick_token(state, "test", "test-sheep") == "mk_sheep_new0"
    assert localstore.account_for_token(state, "test", "mk_sheep_aaaa") is None
    backups = localstore.state_file().parent / userconfig.BACKUP_DIR
    assert any(backups.glob("state.json.*")), "the write took a backup first"


async def test_rotation_is_refused_unsent_on_an_instance_older_than_0_34_1(
    make_client, monkeypatch
):
    _seed(("test", "sheep", "mk_sheep_aaaa", ["test-sheep"]))
    for release in ("0.32.1", "0.34.0", None):
        stub = _RegistryStub(registry_release=release)
        monkeypatch.setattr(registry_tools, "client_for", stub)
        async with make_client(settings=_online()) as client:
            payload = (await client.call_tool("registry_rotate_key", {})).structured_content

        assert stub.calls == [], f"a rotation was sent to registry {release}"
        assert payload["success"] is False and "0.34.1" in payload["message"]
        assert "unchanged" in payload["message"]
    assert localstore.pick_token(localstore.load(), "test", "test-sheep") == "mk_sheep_aaaa"


async def test_a_rotated_key_saved_nowhere_is_handed_over_once(make_client, monkeypatch):
    """A key from the environment has no record to update; withholding the new one would leave
    the account with no working key anyone holds."""
    monkeypatch.setenv("JMC_TEST_API_KEY", "mk_from_env1")
    stub = _RegistryStub()
    monkeypatch.setattr(registry_tools, "client_for", stub)
    async with make_client(settings=_online()) as client:
        payload = (await client.call_tool("registry_rotate_key", {})).structured_content

    assert stub.tokens == ["mk_from_env1"]
    assert payload["success"] is True
    assert payload["data"]["token"] == "mk_sheep_new0"
    assert "shown this once" in payload["message"] and "no saved account" in payload["message"]
    assert localstore.load().accounts == []


async def test_revoking_the_others_marks_this_machines_other_keys_invalid(make_client, monkeypatch):
    _seed(
        ("test", "sheep", "mk_sheep_aaaa", ["test-sheep"]),
        ("test", "goat", "mk_goat_cccc", ["test-goat"]),
    )

    def _second_key(state: localstore.State) -> None:
        # A second machine's key for the same account, saved here too: `save_account` keeps one
        # record per (target, account), so it is added as the record it would be.
        state.accounts.append(
            localstore.StoredAccount(
                target="test", account="sheep", token="mk_sheep_bbbb", saved_at=localstore.now()
            )
        )

    localstore.update(_second_key)
    goat_before = localstore.account_for_token(localstore.load(), "test", "mk_goat_cccc")
    stub = _RegistryStub()
    monkeypatch.setattr(registry_tools, "client_for", stub)
    async with make_client(settings=_online()) as client:
        payload = (
            await client.call_tool(
                "registry_rotate_key", {"revoke_others": True, "namespace": "test-sheep"}
            )
        ).structured_content

    assert payload["success"] is True and "Other keys revoked: 1" in payload["message"]
    assert stub.tokens == ["mk_sheep_aaaa"], "the default owner of test-sheep made the call"
    by_token = {a.token: a for a in localstore.load().accounts}
    assert by_token["mk_sheep_new0"].status == "valid"
    assert by_token["mk_sheep_bbbb"].status == "invalid"
    assert by_token["mk_goat_cccc"] == goat_before, "another account is not touched"
