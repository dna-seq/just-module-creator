"""Which registry instance a call is aimed at, and what each one accepts.

The registry runs **two deployments of one image**: production — the catalog
everyone installs from — and the **polygon**, an instance started with
``REGISTRY_MODE=test``. They do not share a database, an account, a namespace or
an artifact store.

The split exists because a published version is immutable *and* its authored data
is claimed by a name-independent ``content_hash`` that ``yank`` does not release.
So on a single instance every rehearsal permanently burns both a version number
and the right to publish that data under any other name. The polygon accepts
``test-``prefixed data and will hard-delete it again; production refuses it **by
default** — registry 0.14 added an explicit ``allow_test_data`` override, which
this surface does not expose (see ``prod_refusal``).

**Why the write tools default to the polygon.** A forgotten ``target`` there
costs nothing — delete it and go again. The same omission against production is
irreversible.

**Why the catalog reads have no default at all.** They used to default to
production, on the reasoning that it is the world the question is about. That
reasoning was right about the common case and wrong about the common *mistake*:
somebody rehearses a publish on the polygon, reads it straight back without
noticing the read has a different default, gets a 404 and concludes the catalog is
broken. The tool cannot tell which world was meant, so it stops guessing and asks
— ``target`` is a required argument on every catalog read, and the schema's enum
makes the two options visible at the call site.

**A target is declared here and verified by the server.** Registry 0.13 reports
``REGISTRY_MODE`` on ``/health`` and ``/api/v1/version``, and
``RegistryClient(expect_mode=…)`` asserts it before the first call that could
spend anything. So ``client_for`` always passes it: our configuration records
which instance we *meant*, and the guard checks which one *answered*. The two are
deliberately separate — we still never infer a mode ourselves, because that would
make this a second source of truth for something only the server knows.

An unreported mode fails the check rather than passing it: a caller who asked for
the deployment to be verified is worse off believing it was than knowing it could
not be. The remedy for that direction is a server upgrade; the remedy for the
other direction is nothing, because the publish already happened.
"""

from __future__ import annotations

import re
from typing import Any, Literal
from urllib.parse import quote

from just_dna_registry import RegistryError
from just_dna_registry.client import ModeMismatchError, RegistryClient, VersionMismatchError

from just_module_creator.settings import RegistryTarget, Settings

#: What production refuses and the polygon accepts, in each identifier's own
#: spelling. Namespaces and account handles allow hyphens; a module name is
#: validated ``lowercase alphanumeric with underscores``, so `test-panel` is a
#: 422 at publish and can never exist — one rule, two spellings.
#:
#: These duplicate upstream's ``config.Settings.test_data_prefix`` default and
#: ``services.purge.module_name_prefix``. Duplicated rather than imported because
#: both live in modules outside the client's exported surface, and an import that
#: a future client-only wheel drops would take the whole server down at load time
#: for a cosmetic gain. ``tests/test_registry_targets.py`` asserts the two match,
#: so the drift fails the suite instead of surprising an author.
TEST_NAMESPACE_PREFIX = "test-"
TEST_MODULE_PREFIX = "test_"

#: The default for WRITES only, and there is deliberately no read counterpart:
#: a forgotten target on a write costs nothing on the polygon, while a read
#: cannot know which world was meant and now refuses to guess.
DEFAULT_WRITE_TARGET: RegistryTarget = "test"


def client_for(
    target: RegistryTarget,
    settings: Settings,
    *,
    token: str | None = None,
    timeout: float | None = None,
) -> RegistryClient:
    """A client for ``target``, pinned to the mode that target names.

    **The single construction point, so no call site can forget the guard.**
    ``expect_mode`` costs no request — upstream asserts it lazily, on the same
    calls its version guard already covers (publish, import, download, validate,
    check, is_published) and never on a cheap read. That is why it is passed
    uniformly here rather than only where a guarded method happens to be reached:
    the alternative is a per-site judgement about which upstream method is
    guarded today, which is exactly the kind of fact that goes stale silently.

    ``RegistryTarget`` and upstream's mode share one spelling (``prod`` /
    ``test``), so this passes the target through rather than mapping it.
    """
    return RegistryClient(
        settings.registry_url_for(target),
        token=token,
        timeout=settings.registry_timeout if timeout is None else timeout,
        expect_mode=target,
    )


def is_test_namespace(namespace: str) -> bool:
    """Whether ``namespace`` (or an account handle) is spelled as test data."""
    return namespace.startswith(TEST_NAMESPACE_PREFIX)


def is_test_module_name(name: str) -> bool:
    """Whether a *module* name is spelled as test data."""
    return name.startswith(TEST_MODULE_PREFIX)


def describe(target: RegistryTarget, settings: Settings) -> str:
    """``"the polygon (https://…)"`` — for messages that must name the instance."""
    url = settings.registry_url_for(target)
    return f"{'the polygon' if target == 'test' else 'production'} ({url})"


#: The console a registry serves beside its API (registry 0.25+, on by default), and
#: its hash route for one module. Literals rather than an import: upstream keeps
#: them in ``just_dna_registry.ui.mount`` and the console script, and ``mount``
#: imports fastapi, which the client install does not carry.
#: ``tests/test_registry_targets.py`` reads the installed console script and fails
#: if either stops appearing there.
UI_PREFIX = "/ui"
UI_MODULE_ROUTE = "#/m/"


def module_page_url(
    target: RegistryTarget, settings: Settings, *, namespace: str, name: str
) -> str:
    """The module's page in ``target``'s browser console, for handing to a person.

    The console has no per-version route: the page opens on the module's latest
    version, and the others are one click away on it.
    """
    base = settings.registry_url_for(target).rstrip("/")
    return f"{base}{UI_PREFIX}/{UI_MODULE_ROUTE}{quote(namespace, safe='')}/{quote(name, safe='')}"


def prod_refusal(
    target: RegistryTarget, *, namespace: str = "", name: str = "", org: str = ""
) -> str | None:
    """The reason production will refuse these names, or ``None``.

    A local pre-check, not a replacement for the server's: production answers
    ``422 test_data_on_prod`` on its own and remains the authority. Checking here
    costs nothing and turns a round trip into a sentence that says what to do.

    **As of registry 0.14 the server's ban is a default rather than an absolute** —
    ``allow_test_data=true`` is a documented way through, on publish, import and the
    namespace claim, and from 0.46 (S51) on a new account, organisation and organisation
    namespace. This surface deliberately does **not** expose it, so the refusal
    below is now partly *ours*, and it says so rather than claiming the server makes
    it impossible. The reason to keep refusing is the one upstream gives for keeping
    the default: the failure is silent and permanent, because a mistyped namespace
    spends a version number and a global ``content_hash`` that only an operator purge
    frees. An agent that can wave that through on an author's behalf is exactly what
    the polygon default exists to prevent.
    """
    if target != "prod":
        return None
    if namespace and is_test_namespace(namespace):
        return (
            f"A namespace starting {TEST_NAMESPACE_PREFIX!r} is refused on production by default "
            "— `422 test_data_on_prod`, at the claim as well as at the publish. The registry does "
            "have an explicit override and this surface does not offer it, because a mistyped "
            "namespace there spends a version number and a global content hash that only an "
            'operator purge frees. Rehearse under this name on the polygon (target="test"), and '
            "publish to production under a name that is not marked as test data."
        )
    if org and is_test_namespace(org):
        return (
            f"An organisation starting {TEST_NAMESPACE_PREFIX!r} is refused on production by "
            "default from registry 0.46 — `422 test_data_on_prod`. The registry has an explicit "
            "override; this surface does not offer it, because no call deletes an organisation and "
            "it could own no namespace spelled like it there. Rehearse on the polygon "
            '(target="test"), and create the real one under a name not marked as test data.'
        )
    if name and is_test_module_name(name):
        return (
            f"A module name starting {TEST_MODULE_PREFIX!r} is refused on production by default "
            "— `422 test_data_on_prod`. The registry has an explicit override; this surface does "
            'not offer it. Rehearse on the polygon (target="test"); a module published for real '
            "needs a name that is not marked as a test."
        )
    return None


def polygon_naming_note(
    target: RegistryTarget, *, namespace: str = "", name: str = ""
) -> str | None:
    """Advice when polygon data is *not* spelled as test data, or ``None``.

    Advice, never a refusal. The polygon accepts an unprefixed name, and
    rehearsing a publish under the exact name it will carry in production is the
    most useful rehearsal there is — it is the last one before going live. What
    the author should know is the consequence: ``registry purge-test-data``
    sweeps by prefix, so an unprefixed rehearsal is not swept and has to be
    deleted by name.
    """
    if target != "test":
        return None
    unprefixed = [
        f"namespace {namespace!r}" if namespace and not is_test_namespace(namespace) else "",
        f"module name {name!r}" if name and not is_test_module_name(name) else "",
    ]
    named = [n for n in unprefixed if n]
    if not named:
        return None
    return (
        f"Note: {' and '.join(named)} is not spelled as test data "
        f"({TEST_NAMESPACE_PREFIX!r} / {TEST_MODULE_PREFIX!r} prefixes), so the operator's "
        "`purge-test-data` sweep will not pick it up. That is fine — a rehearsal under the real "
        "name is the most faithful one — but clean it up yourself with `registry_delete_version` "
        "or `registry_delete_module` when you are done."
    )


def account_purge_note(handle: str) -> str | None:
    """What an operator's sweep does to a person's account spelled as test data.

    F343. The registry checks a ``test-`` handle on production only, while ``services.purge``
    selects accounts by their **current** handle on whichever instance it is run. From 0.45.3 a
    rename into the prefix warns on the polygon too (S52, ``report["warnings"]``), a registration
    there still does not, and neither says what the prefix is for, so this note stays. Our own
    advice to prefix a rehearsal is about namespaces and modules, and reads as if it covered
    the account too.
    """
    if not is_test_namespace(handle):
        return None
    return (
        f"{handle!r} is spelled as test data, so the operator's `purge-test-data` sweep would "
        "delete this account itself, with its keys and memberships. The "
        f"{TEST_NAMESPACE_PREFIX!r} prefix is for namespaces and module names; an account to keep "
        "needs a name without it."
    )


def org_purge_note(target: RegistryTarget, name: str) -> str | None:
    """The organisation's half of :func:`account_purge_note`, or ``None``.

    F344. The same sweep takes an organisation spelled so, but the advice turns round on the
    polygon: a rehearsal organisation is meant to be collected, as its namespaces are, and no
    call deletes one by hand. An organisation holds no keys, so none are named.
    """
    if not is_test_namespace(name):
        return None
    swept = (
        f"{name!r} is spelled as test data, so the operator's `purge-test-data` sweep would delete "
        "this organisation, with its memberships."
    )
    if target == "test":
        return f"{swept} That suits a rehearsal; one to keep needs a name without the prefix."
    return f"{swept} An organisation to keep needs a name without the prefix."


def namespace_rename_purge_note(target: RegistryTarget, *, old: str, new: str) -> str | None:
    """What a rename across the ``test-`` line changes about the polygon's sweep, or ``None``.

    Polygon only: production refuses a rename into the prefix, and warns itself about one out
    of it (``report["warnings"]``).
    """
    if target != "test" or is_test_namespace(old) == is_test_namespace(new):
        return None
    if is_test_namespace(new):
        return (
            f"{new!r} is spelled as test data, so the operator's `purge-test-data` sweep would "
            f"delete it with every module in it; {old!r} was out of its reach."
        )
    return (
        f"{new!r} is not spelled as test data, so the operator's `purge-test-data` sweep no longer "
        "collects what is in it: delete rehearsals there yourself."
    )


def instance_note(exc: BaseException) -> str:
    """The sentence that says a failure is about the *instance*, not the module.

    Both mismatch types are ``RegistryError`` subclasses, so every ``except
    RegistryError`` arm already catches them and nothing crashes — which is the
    problem this solves. Upstream's message is accurate and reads, to an author,
    like something they did: it names two version numbers beside the module they
    were trying to publish. Neither is theirs to change.

    Deliberately a **suffix on the existing arm** rather than a new ``except``
    clause ahead of it. An arm for a subclass placed after its parent is dead,
    and the failure is silent — the same trap `passes.py` carries an AST guard
    for. There is no ordering to get wrong if there is only ever one arm.

    Empty string when the failure is an ordinary refusal, so a caller can append
    it unconditionally. It takes any exception because the proxy routes catch
    broadly (upstream's text is their answer) and must still tell this one apart.
    """
    server_format, client_format = _contract_formats(exc)
    if isinstance(exc, VersionMismatchError) or server_format is not None:
        return (
            " This is the instance, not your module, and it is not an outage: a retry gets "
            "the same answer. A registry serves one `just-dna-format` contract and refuses a "
            "client on a different 0.x minor in either direction, because compiled artifacts "
            "and their digests do not interoperate across one. Nothing about the spec will "
            "change the answer and recompiling will not either."
            f"{_which_side_moves(server_format, client_format)}"
        )
    if isinstance(exc, ModeMismatchError):
        return (
            " That is a refusal to act on an instance other than the one you named, and "
            "it is the guard working. Check `target`: the polygon and production share no "
            "database, so a call aimed at one and answered by the other is never harmless."
        )
    # Registry 0.38.5: with no memory room for another spec, `/validate`, `/check`,
    # `/derived` and `/drafts` answer this, spending no token. Read here, not in
    # `throttle_note`, because the two proxy routes append only this note, and their own
    # advice for a 503 (a missing lane snapshot) would send the author to the wrong place.
    if getattr(exc, "status_code", None) == 503 and "spec_memory_busy" in str(
        getattr(exc, "detail", "") or ""
    ):
        wait = getattr(exc, "retry_after", None)
        when = f"after about {wait}s" if wait is not None else "in a little while"
        return (
            " The instance is busy: it has no memory room for another spec right now. That is "
            "its load, not your module, and the refusal spent no token. Re-run the same call "
            f"{when}; nothing in the spec changes the answer."
        )
    return ""


#: What each route asks of the caller after a `species_mismatch`, by what its `passes` list
#: names: a `/derived` pass, a `/check` option (a `registry_check` flag), or a `/drafts` source.
_SPECIES_REMEDY: dict[str, str] = {
    "passes": "Call again without those `passes`.",
    "options": "Call again with those options off.",
    "source": "That source does not draft for this organism: author the rows instead.",
}


def species_note(exc: BaseException, asked: Literal["passes", "options", "source"]) -> str:
    """The sentence for registry 0.44's `422 species_mismatch`, empty for any other failure.

    The module states another organism and a pass it asked for answers only for the species its
    source covers, so the instance refused before anything ran and refunded the token. The body
    names them (`passes`, `species`; the reasons are in `errors`). It is neither the spec failing
    to validate nor an argument typo (F326's shape): the call has to drop those passes.
    """
    detail = getattr(exc, "detail", None)
    if not (getattr(exc, "status_code", None) == 422 and isinstance(detail, dict)):
        return ""
    if detail.get("error") == "species_unstated":
        return _unstated_note(detail)
    if detail.get("error") != "species_mismatch":
        return ""
    names = detail.get("passes")
    named = (
        ", ".join(f"`{name}`" for name in names)
        if isinstance(names, list) and names
        else "a pass this call asked for"
    )
    species = detail.get("species")
    stated = f"species {species}" if species is not None else "another species"
    return (
        f" `species_mismatch`: the module states {stated}, and {named} cannot answer for it, so "
        "the instance refused before anything ran and spent no token. This is not your spec "
        f"failing to validate. {_SPECIES_REMEDY[asked]}"
    )


def _unstated_note(detail: dict[str, Any]) -> str:
    """Registry 0.45's `422 species_unstated`: an animal assembly with no `species` line.

    Refused on publish, `/check`, `/derived` and `/drafts`, the last three before anything is
    charged. The body names the build and the taxon to state (`genome_build`,
    `species_to_state`). The repair is the author's declaration, never a dropped pass.
    """
    build = detail.get("genome_build")
    taxon = detail.get("species_to_state")
    line = f"`species: {taxon}`" if taxon is not None else "a `species:` line"
    built = f"its `genome_build` {build}" if build else "its `genome_build`"
    return (
        f" `species_unstated`: `module_spec.yaml` states no species, and {built} is another "
        f"organism's assembly, so the instance asked no source and spent no token. Add {line} "
        "to `module_spec.yaml` (logged through `record_override`) and call again; nothing else "
        "about the spec needs to change."
    )


def duplicate_content_note(exc: BaseException, target: RegistryTarget) -> str:
    """What to do about a publish's `409 duplicate_content`, empty for any other failure (F345).

    The polygon counts the versions this account published, and each one holding the rows is named,
    so all of them have to go; deleting takes a publish right on that namespace, which an account
    can have lost since. Production never frees a claim; its refusal reaches here only
    when the local lookup before the publish could not run or was overtaken.
    """
    detail = getattr(exc, "detail", None)
    if not (
        getattr(exc, "status_code", None) == 409
        and isinstance(detail, dict)
        and detail.get("error") == "duplicate_content"
    ):
        return ""
    held = (
        " `duplicate_content`: what is named above already holds these exact authored rows, and "
        "the registry takes one set of rows under one name."
    )
    if target == "test":
        return (
            f"{held} On the polygon that claim can be freed: if you no longer need "
            "them, delete every version named with `registry_delete_version` and publish again. Or "
            "publish this as a new version of the module that holds them."
        )
    return (
        f"{held} A yank does not release the claim. A new version of the module that holds "
        "them is allowed."
    )


def version_exists_note(exc: BaseException, target: RegistryTarget) -> str:
    """What a publish's `409 version_exists` means, empty for any other failure (F347).

    The registry answers it as a bare string, and counts a yanked version. The occupied number can
    be this author's own publish whose answer was lost, so the way to tell comes first.
    """
    if not (
        getattr(exc, "status_code", None) == 409
        and getattr(exc, "detail", None) == "version_exists"
    ):
        return ""
    held = (
        " `version_exists`: this module already has a version with that number, a yanked one "
        "included. An earlier try of this same publish whose answer was lost may have landed: "
        "`compare_to_published` with this namespace, name and version and "
        f'target="{target}" tells. It landed if `content` and every one of `files` read the same; '
        "`content` alone also matches an older version with the same rows, and a README's text is "
        "not compared. Otherwise publish under another number"
    )
    if target == "test":
        return f"{held}, or free this one with `registry_delete_version`."
    return f"{held}; on production a used number is never free again."


#: The contract versions in upstream's own sentence (`version.compatibility_error`):
#: "just-dna-format contract mismatch: server 0.13.0, client 0.12.3." Read only when the
#: refusal carries no `VersionInfo` (a 409 relayed as text by a route that caught it broadly).
_CONTRACT_MISMATCH = re.compile(r"contract mismatch: server (\S+?), client (\S+?)\.?(?:\s|$)")


def _contract_formats(exc: BaseException) -> tuple[str | None, str | None]:
    """`(server, client)` format versions of a contract refusal, `(None, None)` for any other."""
    if isinstance(exc, VersionMismatchError):
        return exc.server.format, exc.client.format
    found = _CONTRACT_MISMATCH.search(str(getattr(exc, "detail", "") or exc))
    return (found.group(1), found.group(2)) if found else (None, None)


def _minor(version: str | None) -> tuple[int, int] | None:
    """``(major, minor)`` of a version string, or ``None`` when it does not read as one."""
    parts = (version or "").split(".")
    if len(parts) < 2 or not (parts[0].isdigit() and parts[1].isdigit()):
        return None
    return int(parts[0]), int(parts[1])


def _which_side_moves(server: str | None, client: str | None) -> str:
    """Name both contracts and which side is behind, or say it cannot be told (#18)."""
    s, c = _minor(server), _minor(client)
    if s is None or c is None:
        return (
            " `registry_health` names both contracts (`contract_compatible`, `contract_note`); "
            "whichever side is on the older minor is the one that moves."
        )
    named = f" The instance serves just-dna-format {server}; this plugin runs {client}."
    if s > c:
        return (
            f"{named} The plugin is behind: update it to a release on {s[0]}.{s[1]} "
            "(reinstall the plugin, then start a new session or reload plugins)."
        )
    return (
        f"{named} The instance is behind: its operator upgrades it, or the registry is driven "
        f"from a checkout pinned to {server}. An author has nothing to change."
    )


#: Which rate-limit bucket each registry write endpoint sits on, by the tool that calls
#: it. Upstream's `ratelimit.CATEGORIES`; the sizes are the operator's
#: `rate_<bucket>_per_hour` settings and are deliberately not written here. The dry
#: run's bucket is the smallest by design — it spends the deployment's shared standing
#: with gnomAD and NCBI — which is why eleven `registry_check` calls in one batch came
#: back as one verdict, four `503 enrichment_busy` and six `429 rate_limited` (F102).
THROTTLE_BUCKETS = {"check": "enrich", "validate": "validate", "publish": "publish"}


def refusal_codes(exc: BaseException) -> dict[str, int] | None:
    """Registry 0.44's `errors_summary` off a refusal's body (`{code: count}`), or `None`.

    `/validate`, `/check`, a publish's 422 and `/derived`'s 422 carry it; any other failure,
    or an older server, answers `None` (not reported), never `{}`.
    """
    detail = getattr(exc, "detail", None)
    summary = detail.get("errors_summary") if isinstance(detail, dict) else None
    if not isinstance(summary, dict):
        return None
    return {
        str(code): count
        for code, count in sorted(summary.items())
        if isinstance(count, int) and not isinstance(count, bool)
    }


def refusal_codes_note(summary: dict[str, int] | None) -> str:
    """The refusal's codes in one clause, for a message; empty when none were reported."""
    if not summary:
        return ""
    counted = ", ".join(f"`{code}` x{count}" for code, count in summary.items())
    return f" Refused by code: {counted}. Branch on the code, never on the wording."


def throttle_note(exc: RegistryError, endpoint: str) -> str:
    """The sentence that says a refusal is a budget, not the module — and which budget.

    The server answers every exhausted bucket with the same two words, `rate_limited`,
    and a full dry-run gate with `enrichment_busy`; neither names what to do. Both are
    about the *instance's* capacity: nothing in the spec changes the answer, and a
    re-run is the whole repair. Same shape as `instance_note` — a suffix on the one
    `except RegistryError` arm, empty for every other refusal — and the two compose.
    Asked of the registry as its `S23` (name the bucket, derive `Retry-After` from it).
    """
    status = getattr(exc, "status_code", None)
    detail = str(getattr(exc, "detail", "") or "")
    # Registry 0.26.0 answered `S23`: a `429` carries `X-RateLimit-Bucket` and a
    # `Retry-After` derived from that bucket's refill, and `RegistryError` keeps both.
    # The server's word wins over our endpoint map, which stays for an older instance.
    bucket = getattr(exc, "bucket", None) or THROTTLE_BUCKETS.get(endpoint, endpoint)
    wait = getattr(exc, "retry_after", None)
    when = f" in about {wait}s" if wait is not None else " later"
    if status == 429:
        cheap = (
            " `registry_validate` sits on its own, larger bucket and is the pre-flight for a "
            "batch; spend a dry run on the modules that need the network tier."
            if bucket == "enrich"
            else ""
        )
        return (
            f" That is the `{bucket}` rate-limit bucket, per account, refilled by the hour: "
            f"the instance's budget, not your module. Re-run{when}, one at a time.{cheap}"
        )
    if status == 503 and "enrichment_busy" in detail:
        return (
            " The instance runs one dry run at a time and its gate is full — a dry run "
            "from another call, possibly your own batch, is still running. A busy refusal "
            f"spends no `enrich` token since registry 0.26.0; wait{when} and re-run these "
            "sequentially, never in parallel."
        )
    return ""
