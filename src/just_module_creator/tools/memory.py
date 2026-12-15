"""ESSENTIALS — what this machine remembers between sessions: registry accounts and the todo list.

Both live in `localstore`'s `state.json` beside the user config file, so they survive
plugin updates and are the same for every host and project. Every write backs the file
up first and verifies the copy.

The two tools share a module because they share the store and nothing else. What they
are for differs: accounts decide which token a registry call uses (`auth.resolve_api_key`
picks by namespace), and the todo list is where an agent leaves the next session what
still has to be done or decided, since nothing else carries it across a restart.
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from anyio.to_thread import run_sync
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from just_dna_registry import RegistryError
from mcp.types import ToolAnnotations

from just_module_creator import accountcheck, compare, localstore
from just_module_creator.logging_setup import get_logger
from just_module_creator.models import AccountsResult, AccountView, TodoResult, TodoView
from just_module_creator.settings import RegistryTarget, Settings
from just_module_creator.targets import client_for, describe
from just_module_creator.tools._shared import resolve_dir

log = get_logger()


def _tail(value: str | None) -> str | None:
    if value is None:
        return None
    return f"…{value[-4:]}" if len(value) > 8 else "…"


def _views(state: localstore.State, target: str | None) -> list[AccountView]:
    return [
        AccountView(
            target=a.target,
            account=a.account,
            token=_tail(a.token) or "…",
            install_id=_tail(a.install_id),
            namespaces=a.namespaces,
            default=a.default,
            saved_at=a.saved_at,
            namespaces_checked_at=a.namespaces_checked_at,
            status=a.status,
            status_at=a.status_at,
            status_detail=a.status_detail,
        )
        for a in sorted(state.accounts, key=lambda a: (a.target, a.account))
        if target is None or a.target == target
    ]


def _todo_views(records: list[localstore.TodoRecord]) -> list[TodoView]:
    return [TodoView(**r.model_dump()) for r in sorted(records, key=lambda r: r.id)]


def _spec_path(text: str, settings: Settings) -> Path | None:
    """The spec directory `text` names, resolved, or None (F219).

    Through `resolve_dir`, so `JMC_WORKSPACE` holds: a directory outside it is not
    resolved and its value matches as written.
    """
    if not Path(text).expanduser().is_dir():
        return None
    try:
        return resolve_dir(text, settings)
    except ToolError:
        return None


def _stored(raw: str | None) -> str | None:
    """A stored `module` value as compared: as written, a trailing slash aside, never resolved.

    F229: resolving a stored relative value read it against the READER's cwd, so a session
    standing in one benchmark run listed a sibling run's records as its own. `add` stores an
    existing directory resolved, so only a value that named no directory when written is
    relative, and it matches only as written.
    """
    text = (raw or "").strip()
    return (text.rstrip("/") or text) if text else None


def _module_keys(raw: str | None, settings: Settings) -> set[str]:
    """The stored values one queried `module` value matches (F219, F229).

    A spec directory is the same module with a trailing slash, relative or absolute, and
    `add` stores it resolved, so a query naming an existing directory matches its resolved
    path alone: a stored value that only spells it alike is another directory's, a hint.
    A `namespace/name` or a bare name names no directory here and matches as written.
    """
    text = _stored(raw)
    if text is None:
        return set()
    path = _spec_path(text, settings)
    return {str(path)} if path is not None else {text}


def _spec_name(path: Path) -> str | None:
    """`module.name` from a spec directory's `module_spec.yaml`, as declared."""
    name = compare.read_build(path)[1].get("name")
    return str(name) if name else None


def _query_names(raw: str | None, settings: Settings) -> set[str]:
    """The bare module names a queried value may stand for: a hint, never a match (F229).

    A directory answers to its folder name and its `module.name`, which is what ties
    `r44_hfe_check` to `test-sheep/test_hfe_hemochromatosis`; anything else to its last
    `/` segment.
    """
    text = _stored(raw)
    if text is None:
        return set()
    path = _spec_path(text, settings)
    if path is None:
        return {text.rsplit("/", 1)[-1]}
    return {path.name} | ({name} if (name := _spec_name(path)) else set())


def _stored_names(stored: str) -> set[str]:
    """The same for a stored value, read without the reader's cwd: an absolute directory that
    still exists adds its `module.name`; one that is gone answers to its folder name only."""
    names = {stored.rsplit("/", 1)[-1]}
    path = Path(stored)
    if path.is_absolute() and path.is_dir() and (name := _spec_name(path)):
        names.add(name)
    return names


def _module_key(raw: str | None, settings: Settings) -> str | None:
    """What `add` stores: an existing directory's resolved path, else the text as given."""
    text = (raw or "").strip()
    if not text:
        return None
    path = _spec_path(text, settings)
    return str(path) if path is not None else (text.rstrip("/") or text)


def register_memory(mcp: FastMCP, settings: Settings) -> None:
    def _whoami(target: RegistryTarget, token: str) -> dict:
        with client_for(target, settings, token=token) as client:
            return dict(client.whoami())

    def _result(success: bool, message: str, target: str | None) -> AccountsResult:
        return AccountsResult(
            success=success,
            message=message,
            accounts=_views(localstore.load(), target),
            state_file=str(localstore.state_file()),
        )

    @mcp.tool(
        annotations=ToolAnnotations(
            title="Registry accounts saved on this machine",
            read_only_hint=False,
            idempotent_hint=False,
            destructive_hint=True,
            open_world_hint=True,
        ),
    )
    async def registry_accounts(
        action: Literal["list", "add", "refresh", "set_default", "forget"] = "list",
        target: RegistryTarget | None = None,
        account: str | None = None,
        token: str | None = None,
        install_id: str | None = None,
    ) -> AccountsResult:
        """The registry accounts saved on this machine, each with its token and namespaces.

        Registry calls pick the saved account that owns the namespace they name, or the
        default account when they name none, and ask when nothing matches.
        `registry_register` saves a new account itself. `add` saves a token you already hold
        (omit `token` to import this instance's env token and `JMC_INSTALL_ID`), asking the
        registry for its account and namespaces; `refresh` re-checks every token, recording `valid`,
        `invalid`, `unreachable` or `timeout` with its time, and re-reads namespaces — the
        server already does this when it starts (skipping answers under an hour old) and
        saves the environment's token there too, so read `list` first. `set_default` needs
        `target` and `account`; `forget` deletes one saved account — ask the author first.
        Every change backs the file up; secrets come back shortened.
        """
        if action == "list":
            return _result(True, "Saved accounts.", target)

        if action in ("set_default", "forget"):
            if target is None or account is None:
                raise ToolError(f"`{action}` needs both `target` and `account`.")

            def _change(state: localstore.State) -> bool:
                found = [a for a in localstore.accounts_for(state, target) if a.account == account]
                if not found:
                    return False
                if action == "forget":
                    state.accounts.remove(found[0])
                else:
                    for a in localstore.accounts_for(state, target):
                        a.default = a.account == account
                return True

            changed = localstore.update(_change)
            verb = "Forgot" if action == "forget" else "Default is now"
            return _result(
                changed,
                f"{verb} {account} on {describe(target, settings)}."
                if changed
                else f"No saved account {account!r} on {describe(target, settings)}.",
                target,
            )

        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")

        if action == "add":
            if target is None:
                raise ToolError("`add` needs `target`: a token is valid on one instance only.")
            key = (token or "").strip() or settings.registry_token(target)
            # Importing the environment's token brings the environment's install-id with it:
            # the two were set up together, and a saved account without its install-id has
            # lost the one recovery path the store exists to keep.
            given_id = (install_id or "").strip() or (
                (settings.install_id or "").strip() or None if not (token or "").strip() else None
            )
            if not key:
                raise ToolError(
                    f"No token given and none in the environment for {describe(target, settings)}."
                )
            try:
                payload = await run_sync(lambda: _whoami(target, key))
            except RegistryError as exc:
                return _result(
                    False,
                    f"{describe(target, settings)} refused this token ({exc}); nothing was saved.",
                    target,
                )
            name = str(payload.get("account") or "")
            if not name:
                return _result(False, "The registry named no account; nothing was saved.", target)
            namespaces = [str(n) for n in payload.get("namespaces") or []]
            localstore.update(
                lambda state: localstore.save_account(
                    state,
                    target=target,
                    account=name,
                    token=key,
                    install_id=given_id,
                    namespaces=namespaces,
                )
            )
            return _result(True, f"Saved {name} on {describe(target, settings)}.", target)

        # refresh: the same check the server runs at start, on request.
        checks = await run_sync(lambda: accountcheck.validate_saved(settings, target))
        counts: dict[str, int] = {}
        for check in checks:
            counts[check.status] = counts.get(check.status, 0) + 1
        summary = ", ".join(f"{n} {status}" for status, n in sorted(counts.items())) or "none saved"
        return _result(
            all(c.status == "valid" for c in checks),
            f"Checked {len(checks)} account(s): {summary}.",
            target,
        )

    @mcp.tool(
        annotations=ToolAnnotations(
            title="Todo list kept on this machine",
            read_only_hint=False,
            idempotent_hint=False,
            destructive_hint=False,
            open_world_hint=False,
        ),
    )
    def todo(
        action: Literal["list", "add", "done", "reopen"] = "list",
        text: str | None = None,
        module: str | None = None,
        id: int | None = None,
        include_done: bool = False,
    ) -> TodoResult:
        """A todo list that outlives the session: what is left to do or decide, and for what.

        `add` takes `text` and optionally `module` (`namespace/name` or a spec directory);
        `done` / `reopen` take the `id`; `list` filters by `module` and shows closed records
        with `include_done`. The two spellings are two keys: `same_name_elsewhere` lists
        open records filed under another key of the same module name, so an empty list is
        not nothing pending until it is read. Leave a record whenever work stops with
        something undone or a decision pending, and read the list for a module before
        resuming it. Nothing is deleted; every change backs the file up.
        """
        message = "Todo list."
        if action == "add":
            body = (text or "").strip()
            if not body:
                raise ToolError("`add` needs `text`.")
            record = localstore.update(
                lambda state: localstore.add_todo(state, body, _module_key(module, settings))
            )
            message = f"Added #{record.id}."
        elif action in ("done", "reopen"):
            if id is None:
                raise ToolError(f"`{action}` needs `id`.")
            target_id = id

            def _close(state: localstore.State) -> bool:
                for record in state.todos:
                    if record.id == target_id:
                        record.done_at = localstore.now() if action == "done" else None
                        return True
                return False

            if not localstore.update(_close):
                raise ToolError(f"No todo #{target_id}.")
            message = f"#{target_id} {'closed' if action == 'done' else 'reopened'}."

        state = localstore.load()
        wanted = _module_keys(module, settings)

        def _matches(stored: str | None) -> bool:
            # F219: compared as strings, a trailing slash or a relative spelling of the same
            # spec directory listed nothing, which a resuming agent reads as nothing pending.
            # F229: the stored side is never resolved, so the reader's cwd cannot attach it.
            return not wanted or _stored(stored) in wanted

        records = [
            r for r in state.todos if _matches(r.module) and (include_done or r.done_at is None)
        ]
        open_count = sum(1 for r in state.todos if r.done_at is None and _matches(r.module))
        # F229: a `namespace/name` and the spec directory of one module are two keys, and
        # nothing on disk maps one to the other (the spec carries no namespace). Joining
        # them would also merge benchmark runs that share a name, so open records filed
        # under another key of the same name are shown apart, never counted.
        names = _query_names(module, settings) if wanted else set()
        elsewhere = [
            r
            for r in state.todos
            if names
            and r.done_at is None
            and r.module
            and not _matches(r.module)
            and names & _stored_names(_stored(r.module) or "")
        ]
        if elsewhere and open_count == 0:
            message += (
                f" Nothing is filed under this key, but {len(elsewhere)} open record(s) are filed "
                "under another key of the same module name (`same_name_elsewhere`): read them "
                "before taking this as nothing pending."
            )
        return TodoResult(
            message=message,
            todos=_todo_views(records),
            open_count=open_count,
            same_name_elsewhere=_todo_views(elsewhere),
            state_file=str(localstore.state_file()),
        )
