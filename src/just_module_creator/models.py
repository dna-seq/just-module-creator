"""Pydantic models used as structured tool inputs/outputs.

These are deliberately *trimmed* views of the upstream result objects rather
than the upstream models themselves. Two reasons:

* ``CompilationResult.manifest`` is a deep nested ``ModuleManifest``; inlining
  its schema into every tool's output contract costs an agent more context than
  the answer is worth. We surface the handful of manifest fields an author acts
  on and point at ``manifest.json`` for the rest.
* Upstream distinguishes ``error`` / ``warning`` / ``info`` and
  ``applied`` / ``refusal``. Those distinctions are load-bearing, so they are
  preserved field-for-field here rather than flattened to a boolean. Note what
  that preservation is *for*: an ``applied: false`` is upstream reporting what
  **it** did, and rewriting it would misreport another layer's act. It is not a
  claim that this layer may not write — see CLAUDE.md §2, which says the
  opposite — and three-valued answers stay three-valued because a check that
  could not run is not a check that passed.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator

from just_module_creator import cli_map
from just_module_creator.overrides import OverrideRecord, QueuedOverride

# --------------------------------------------------------------------------- #
# Generic envelopes
# --------------------------------------------------------------------------- #

# 0.10 (RM468): the enricher keeps live answers in a host-wide store, so a fresh-looking answer
# may be a stored one. Which it was is attribution, as a routed answer's `answered_by` is
# (CLAUDE.md §2), so every result an upstream lookup feeds carries this field.
ANSWER_USAGE = (
    "Per live source, how many subjects came from the host's stored answers and how many were "
    "asked live, at which source release (`Answer store <source> release=… stored=N live=M`, "
    "upstream's wording). Since 0.10 the enricher keeps live answers between runs, so a "
    "fresh-looking answer may be a stored one. With the store off the line reads "
    "`Live lookups (answer store off) <source> live=M`: every answer was asked live. Empty "
    "when no live source was asked."
)


class OpResult(BaseModel):
    """Generic success/failure envelope for fallible tools.

    Tools return this (with ``success=False``) instead of raising, so an agent
    gets an actionable message rather than a protocol-level error.
    """

    success: bool = Field(description="Whether the operation succeeded.")
    message: str = Field(description="Human-readable summary or error.")
    data: dict | None = Field(default=None, description="Optional payload.")


class AccountView(BaseModel):
    """One saved registry account, with its secrets shortened."""

    target: str = Field(description="The instance: `prod` or `test` (the polygon).")
    account: str = Field(description="The account name the registry reports.")
    token: str = Field(description="The token's last four characters.")
    install_id: str | None = Field(description="The install-id's last four characters, if saved.")
    namespaces: list[str] = Field(description="Namespaces this account owns, as last read.")
    default: bool = Field(description="Used for calls on this instance that name no namespace.")
    saved_at: str = Field(description="When the record was last written (ISO-8601 UTC).")
    namespaces_checked_at: str | None = Field(
        description="When the namespaces were last read from the registry."
    )
    status: str = Field(
        description="The last check of this token: `valid`, `invalid` (the registry refused "
        "it), `unreachable`, `timeout` or `unchecked`. Only `invalid` stops it being used; the "
        "server checks every saved token when it starts."
    )
    status_at: str | None = Field(description="When that answer was given (ISO-8601 UTC).")
    status_detail: str | None = Field(description="The error behind a status other than valid.")


class AccountsResult(BaseModel):
    """What `registry_accounts` did, and every saved account it concerns."""

    success: bool = Field(description="Whether the action did what was asked.")
    message: str = Field(description="What happened, and anything to ask the author.")
    accounts: list[AccountView] = Field(description="The saved accounts, after the action.")
    state_file: str = Field(description="Where accounts and todos are kept on this machine.")


class TodoView(BaseModel):
    """One todo record."""

    id: int = Field(description="Stable number; pass it to `done` / `reopen`.")
    text: str = Field(description="What has to be done or decided.")
    module: str | None = Field(description="The module it belongs to, if any.")
    created_at: str = Field(description="When it was added (ISO-8601 UTC).")
    done_at: str | None = Field(description="When it was closed; null while open.")


class TodoResult(BaseModel):
    """The todo list after an action."""

    message: str = Field(description="What happened.")
    todos: list[TodoView] = Field(description="The matching records, oldest first.")
    open_count: int = Field(description="Open records matching the filter.")
    same_name_elsewhere: list[TodoView] = Field(
        default_factory=list,
        description="With a `module` filter: open records filed under another key whose module "
        "name matches, such as a `namespace/name` beside the spec directory, or another directory "
        "of the same name (benchmark runs share one). Possibly this module, possibly another; "
        "never in `todos` or `open_count`. A stored directory that is gone is compared by its "
        "folder name only.",
    )
    state_file: str = Field(description="Where accounts and todos are kept on this machine.")


class SettingState(BaseModel):
    """One setting: what is in force, where it came from, and what the user config file holds."""

    name: str = Field(description="The variable name.")
    in_force: str | None = Field(
        description="The value this server is using now; null when unset. Secrets show their last "
        "four characters."
    )
    source: str | None = Field(
        description="Where the value in force came from: `environment`, `project .env (<path>)` or "
        "`user config (<path>)`. null when unset."
    )
    saved: str | None = Field(
        description="What the user config file holds for this name, if anything."
    )
    previous: str | None = Field(
        default=None,
        description="The value that was saved before this call: replaced, or kept because "
        "`replace` was false.",
    )
    written: bool = Field(description="Whether this call wrote the file.")
    config_file: str = Field(description="The user config file this server reads and writes.")
    note: str = Field(description="What happened, in one sentence.")


class ToolboxGroup(BaseModel):
    """One layer-2 group, as `toolbox` reports it."""

    name: str = Field(description="Pass this to `toolbox(groups=[...])` to reveal it.")
    summary: str = Field(description="What the group is for, in one line.")
    tools: list[str] = Field(description="The tools it holds.")
    tool_count: int = Field(
        description="How many tools the group holds — the length of `tools`, and nothing a "
        "layered server could measure for itself, since visibility filtering hides its own "
        "second layer from it. That every named tool is really registered is guaranteed by "
        "`test_every_registered_tool_is_in_exactly_one_group` rather than by this count."
    )
    approx_tokens: int = Field(
        description="Roughly what listing this group costs you, characters divided by 4. An "
        "ESTIMATE, not a measurement: on this surface it reads about 8% high against a real "
        "tokenizer. It is here so a reveal is a decision rather than a reflex."
    )


class ToolboxResult(BaseModel):
    """Result of a `toolbox` call: the roster, and what this session just revealed."""

    layered: bool = Field(
        description="Whether this server is holding tools back at all (`JMC_TOOLBOX=layered`). "
        "False means every tool is already listed and a reveal changes nothing."
    )
    revealed: list[str] = Field(
        default_factory=list, description="Groups revealed to THIS session by this call."
    )
    groups: list[ToolboxGroup] = Field(
        default_factory=list, description="The whole layer-2 roster, revealed or not."
    )
    message: str = Field(description="Human-readable summary.")


class AuthResult(BaseModel):
    """Result of an ``authenticate`` call (scoped to the calling session)."""

    authenticated: bool = Field(description="Whether the token was accepted.")
    unlocked_tools: list[str] = Field(
        default_factory=list, description="Registry tools now usable in THIS session."
    )
    target: str | None = Field(
        default=None,
        description=(
            "Which instance answered: 'prod' (the published catalog) or 'test' (the polygon, "
            "where a publish is a rehearsal and can be deleted again). Kept on the result "
            "because nothing in a registry payload says which one it came from."
        ),
    )
    registry_url: str | None = Field(
        default=None, description="The instance this token was stored against."
    )
    message: str = Field(description="Human-readable summary.")


class RegistrationResult(BaseModel):
    """Result of ``registry_register`` — a freshly minted account and API key.

    Both secrets travel back to the caller because neither can be recovered from
    anywhere else: the registry has no email and no admin, so the install-id IS
    the account, and the token is what a later session authenticates with.
    """

    registered: bool = Field(description="Whether the registry minted a token.")
    account: str | None = Field(
        default=None,
        description=(
            "The account name the REGISTRY reports, which is authoritative. It differs from the "
            "name you asked for when the install-id already belonged to an account — see message."
        ),
    )
    namespaces: list[str] = Field(
        default_factory=list,
        description="Namespaces this account already owns. Empty on a brand-new account.",
    )
    token: str | None = Field(
        default=None,
        description=(
            "The API key. SECRET — already saved on this machine with the account "
            "(`registry_accounts`); never commit it, and never write it into a "
            "module, fixture or doc. It is only valid on the instance that issued it."
        ),
    )
    install_id: str | None = Field(
        default=None,
        description=(
            "The proof-of-work id bound to this account. SAVE IT: it is the account's ONLY "
            "recovery path — re-registering it reissues a key for the same account, and there is "
            "no email or admin to recover through. Saved on this machine with the account "
            "(`registry_accounts`). Empty when it was reused from the environment or the saved "
            "account (`install_id_origin`), so an existing secret is not repeated."
        ),
    )
    install_id_origin: str | None = Field(
        default=None,
        description=(
            "Where the install-id came from: 'argument', 'environment', 'saved account' or "
            "'generated'. For 'environment' and 'saved account' `install_id` is left empty: "
            "the secret is already where this names, and is not repeated into the transcript."
        ),
    )
    stored_for_session: bool = Field(
        default=False,
        description="Whether the token was stored in THIS session, so registry tools now work.",
    )
    target: str | None = Field(
        default=None,
        description=(
            "Which instance answered: 'prod' (the published catalog) or 'test' (the polygon, "
            "where a publish is a rehearsal and can be deleted again). Kept on the result "
            "because nothing in a registry payload says which one it came from."
        ),
    )
    registry_url: str | None = Field(default=None, description="The registry that was addressed.")
    message: str = Field(description="Human-readable summary, or why registration failed.")


class NamespaceAvailability(BaseModel):
    """Whether a namespace could be claimed — the pre-flight for an irreversible claim.

    ``valid`` and ``available`` are kept apart deliberately. An illegal name is
    not a free one, and collapsing the two into a single boolean would answer
    "can I claim this?" with the same value for "no, it is taken" and "no, that
    is not a legal namespace" — two different problems with different fixes.
    """

    namespace: str = Field(description="The namespace that was checked.")
    valid: bool = Field(
        description="Whether the name is a legal namespace: lowercase alphanumeric with hyphens."
    )
    available: bool = Field(description="Whether no account owns it yet.")
    target: str | None = Field(
        default=None,
        description=(
            "Which instance answered: 'prod' (the published catalog) or 'test' (the polygon, "
            "where a publish is a rehearsal and can be deleted again). Kept on the result "
            "because nothing in a registry payload says which one it came from."
        ),
    )
    registry_url: str | None = Field(default=None, description="The registry that was asked.")
    requires_allow_test_data: bool | None = Field(
        default=None,
        description=(
            "True when the name is claimable here but only if the caller asks explicitly — a "
            "`test-`prefixed namespace on production. **`available: true` with this set is not a "
            "green light**: the plain claim is refused, and this server does not offer the "
            "override. null means the instance did not report it (pre-0.14)."
        ),
    )
    warnings: list[str] = Field(
        default_factory=list,
        description="The instance's own warnings about claiming this name. Read them.",
    )
    message: str = Field(description="Human-readable summary.")


# --------------------------------------------------------------------------- #
# Schema discovery
# --------------------------------------------------------------------------- #
class SchemaVersions(BaseModel):
    """Which installed packages produced a generated schema answer.

    Stamped on every answer whose content is derived from the upstream pydantic
    models, so the answer carries the provenance of its own content.
    """

    format_version: str = Field(
        description=(
            "Installed `just-dna-format` version, read from package metadata at import. "
            "COMPARE IT against the version you expect: every column list, vocabulary and "
            "requirement on this answer was generated from that release's models, so a "
            "version older than the one you installed means a stale process is serving the "
            "answer — a cached plugin build, most often — and the schema it describes is "
            "not the schema the compiler will apply. Nothing else in the answer reveals that."
        )
    )
    compiler_version: str = Field(
        description=(
            "Installed `just-dna-compiler` version, on the same terms. It is here because "
            "the table roster, the requirement shapes, the templates and the "
            "redundancy/attestation maps are the compiler's projection of the format's "
            "models, so a skew in either package moves this answer."
        )
    )


_PRODUCED_BY_WHY = (
    "The installed packages whose live models generated this answer. Read it whenever a "
    "column, vocabulary or requirement here disagrees with what you expected: this answer "
    "is only as current as the process serving it, and the version is the only thing in it "
    "that says so."
)


class TableKind(BaseModel):
    """One authorable table kind and what its rows are about."""

    csv: str = Field(description="File name inside the spec directory.")
    model: str = Field(description="Pydantic model backing the rows.")
    subject: str = Field(description="What one row is about — how to choose this kind.")
    keyed_on: str = Field(
        description="The columns that decide whether two rows are the same row — what an append "
        "collides on. Generated from the model's own key declaration, so it is the same answer "
        "the compiler's duplicate check uses. Read it beside `key_rule`: on a binning kind these "
        "columns are the GROUP, not a uniqueness key. A kind carrying a second-level key shows "
        "it here too, as the fallback used on a row that lacks the first."
    )
    key_rule: str | None = Field(
        default=None,
        description="What a collision on those columns MEANS, and the three answers are not "
        "interchangeable. `equality` — two rows with the same key are the same row, and a second "
        "one is a duplicate. `overlap` — the key is a bin group and rows conflict by overlapping "
        "ranges within it, so two identical keys are legal and two different ones can still "
        "clash. `subject` — one subject legitimately carries several rows (one rsID resolving to "
        "several loci), so a repeat is not a duplicate at all. `null` when the kind declares no "
        "key; withheld rather than guessed.",
    )
    companions: list[str] = Field(
        default_factory=list,
        description="Kinds that must be present alongside this one. `variants.csv` pulls "
        "`studies.csv` unconditionally — a variant claim needs grounding evidence however the "
        "module is composed — while `studies.csv` pulls `variants.csv` in only when it is the "
        "only recognised table asked for: beside a binning table a study row grounds the "
        "thresholds and the module needs no variant. Never add an empty table to keep another "
        "company.",
    )
    deprecated: bool = Field(
        default=False,
        description="True when this is an older spelling of another kind on this list. It still "
        "reads, and it is removed at format 1.0. Never create one.",
    )
    preferred: str | None = Field(
        default=None,
        description="The spelling a NEW file takes, when it differs from `csv`. Both spellings "
        "back the same model, and a module carrying both is refused rather than merged — so "
        "write to the file that is already there, and use this name only when neither exists.",
    )


class TableList(BaseModel):
    """The authorable table kinds, plus the machine-produced sidecars."""

    tables: list[TableKind] = Field(description="Hand-authored table kinds.")
    sidecars: list[str] = Field(
        description="Machine-produced files: an enricher pass writes each one and the compiler "
        "fact-hashes it. Read them, never hand-finish them — `describe_machine_table` answers the "
        "columns of any name on this list. Derived from the installed toolchain rather than "
        "listed, so it grows when upstream adds a fact table. `licensing.csv` (formerly "
        "`sources.csv`) is "
        "deliberately NOT here: it is the one fact sidecar a human writes, so it is a table kind "
        "above, with a template and a linter like any other."
    )
    note: str = Field(description="The composition rule in one line.")
    produced_by: SchemaVersions = Field(description=_PRODUCED_BY_WHY)


class SpecBlock(BaseModel):
    """One nested block of ``module_spec.yaml`` — the fields under one YAML key."""

    key: str = Field(
        description="The YAML path that opens this block, dotted where a block nests inside "
        "another (`module`, `weighting`). Write the fields below indented under it."
    )
    model: str = Field(description="Pydantic model validating this block.")
    repeated: bool = Field(
        description="True when the key takes a LIST of these blocks — `authorship:` is one entry "
        "per contributor — so a single mapping under that key is the wrong shape."
    )
    category: str = Field(
        description="Whether the block itself is `required`, `defaulted` or `optional` on the "
        "file. Read it on the block before reading it on the fields: an optional block whose "
        "fields are required is one to write completely or leave out entirely, since opening "
        "the key commits you to what is under it."
    )
    description: str | None = Field(
        default=None, description="What the block is for, from the field that declares it."
    )
    fields: list[dict] = Field(
        description="Per-field name, type, category, description and vocabulary, generated from "
        "the live model — the same content `authoring_reference` carries for this model, so the "
        "two surfaces cannot disagree."
    )


class SpecFileDescription(BaseModel):
    """Full generated description of ``module_spec.yaml``: its top-level keys and its blocks.

    A separate model from ``TableDescription`` rather than a value it can carry, for the
    same reason ``MachineTableDescription`` is separate: three of that model's fields —
    ``requirements`` (from ``authoring_requirements``, which answers for CSV kinds only),
    ``key`` (what makes two ROWS the same row) and ``redundancy_bearing`` (per-column
    cross-checks) — would each have to be filled with an empty value here, and an empty
    ``requirements`` reads as *no requirements* rather than as *the question does not
    apply*. This file has requirements; they are simply per-field and per-block, which is
    what ``category`` on each entry below says.
    """

    file: str = Field(description="The file this describes, inside the spec directory.")
    model: str = Field(description="Pydantic model validating the whole file.")
    hand_authored: Literal[True] = Field(
        default=True,
        description="Always true. A human (or the agent driving for them) writes this file; "
        "`scaffold_module` creates it with `<<REPLACE>>` markers and nothing else fills it in.",
    )
    keys: list[dict] = Field(
        description="The top-level keys, in declaration order. Each carries its type, its "
        "description and `category` — the same three-way `required` / `defaulted` / `optional` "
        "split every schema answer here uses, but read it as YAML rather than as a CSV cell: "
        "**a `defaulted` key may simply be omitted and its default applies** (measured: a spec "
        "carrying nothing but `module:` validates). The CSV rule that a defaulted column must be "
        "written out is about an empty cell in a row, and this file has no rows. `block` names "
        "the entry in `blocks` below that a key opens, or is null for a plain scalar key."
    )
    blocks: list[SpecBlock] = Field(
        description="Every nested block reachable from the file's own model, discovered by "
        "walking the live annotations rather than from a list kept here — so a block upstream "
        "adds arrives with its fields attached."
    )
    registry_stamped: dict[str, str] = Field(
        default_factory=dict,
        description="key -> why an author must NOT write it: keys the format knows about that a "
        "publishing registry stamps instead. They live in the `module:` block's namespace and it "
        "is `extra=forbid`, so authoring one is refused rather than ignored. `module.version` is "
        "deliberately absent from this map — that one IS yours to write.",
    )
    note: str = Field(description="What this file is, and what it is not, in one line.")
    produced_by: SchemaVersions = Field(description=_PRODUCED_BY_WHY)


class TableRequirements(BaseModel):
    """The three shapes of requiredness for one table kind.

    ``defaulted`` is the one a plain schema dump hides: not required, and yet an
    empty cell arrives as ``None`` and fails on type. Write the default out.
    """

    csv: str = Field(description="The table kind.")
    always: list[str] = Field(description="Columns required on every row.")
    any_of: list[list[str]] = Field(
        description="Alternative identity groups; satisfy at least one group."
    )
    defaulted: dict[str, Any] = Field(
        description="column -> default. NEVER leave these empty: an empty cell is "
        "None, not the default, and fails on type."
    )
    optional: list[str] = Field(description="Columns that may be omitted or blank.")
    produced_by: SchemaVersions = Field(description=_PRODUCED_BY_WHY)


class TableDescription(BaseModel):
    """Full generated description of a table kind: columns, vocabularies, pick-lists."""

    csv: str = Field(description="The table kind.")
    model: str = Field(description="Pydantic model backing the rows.")
    hand_authored: Literal[True] = Field(
        default=True,
        description="Always true on this answer, and it is here so the distinction is readable "
        "without prose: `describe_table` answers only about tables a human writes. A "
        "machine-produced table is answered by `describe_machine_table`, whose answer carries "
        "this key as `false`.",
    )
    columns: list[dict] = Field(description="Per-column type, category and vocabulary.")
    requirements: dict = Field(description="Same content as `table_requirements`.")
    key: dict = Field(
        default_factory=dict,
        description="What makes two rows of this kind the same row: the key `columns`, the "
        "`rule` that decides what a collision means (`equality` / `overlap` / `subject`), the "
        "columns the compiler `stamped` for you, and a `fallback` key where the kind has a "
        "second level. This is what a second pass appends against — read it before re-running "
        "anything that writes here.",
    )
    redundancy_bearing: dict[str, str] = Field(
        default_factory=dict,
        description="column -> the check that later cross-examines it, and where the checker "
        "cannot see THIS table the entry says so. Filling one from the source that checks it "
        "makes the check compare that source with itself: it agrees perfectly, and the row moves "
        "from honestly unverified to apparently verified, which is the state nothing downstream "
        "can tell from a real one.",
    )
    attestation_bearing: list[str] = Field(
        default_factory=list,
        description=(
            "Columns whose content asserts that somebody READ something — the sharper case "
            "inside `redundancy_bearing`. The rule is attribution, not abstention: quote what "
            "you actually located, verbatim, from text you actually retrieved, and record who "
            "located it in `curator` on the same row. An agent reading a fetched article is a "
            "reading that happened; a passage never retrieved, or the article's own title used "
            "as a quote, is not — a title is always inside its own fulltext, so it passes the "
            "quote check while witnessing nothing. What a located quote costs is the "
            "independence of one check: verifying it against the same fulltext it came from "
            "pairs the quote with its citation and no longer evidences the claim. State that; "
            "never use it to leave the column empty."
        ),
    )
    produced_by: SchemaVersions = Field(description=_PRODUCED_BY_WHY)


class MachineTableDescription(BaseModel):
    """Full generated description of a MACHINE-produced table — read it, never write it.

    A separate model from ``TableDescription`` rather than a flag on it, because the
    two answers are different questions. ``TableDescription`` carries
    ``requirements`` (what an author must supply), ``redundancy_bearing`` and
    ``attestation_bearing`` (which cells an author must reason out independently) —
    three fields whose whole subject is authoring, and every one of them would have
    to be filled with an empty value here. An empty ``requirements`` reads as *no
    requirements*, which is a different claim from *the question does not apply*.

    So the fields that only make sense for an author are absent, and what is left is
    the columns plus a refusal.
    """

    csv: str = Field(description="The sidecar's file name inside the spec directory.")
    model: str = Field(description="Pydantic model backing the rows.")
    hand_authored: Literal[False] = Field(
        default=False,
        description="Always false. This table is written by a machine — an enricher pass — and "
        "fact-hashed by the compiler. Nothing on this surface offers a template for it or lints "
        "rows for it, and that is deliberate rather than missing.",
    )
    columns: list[dict] = Field(
        description="Per-column type, category, description and vocabulary, generated from the "
        "live model. Read these to understand a sidecar the passes produced — several of these "
        "facts exist nowhere else in the module."
    )
    key: dict = Field(
        default_factory=dict,
        description="The key the writing pass MERGES on — the question to ask before re-running "
        "anything that writes here, because a row whose key matches yours is a row the pass "
        "updates and one whose key does not is a row it appends beside yours. `rule` says what a "
        "collision means: `equality` (same key, same row), or `subject` (one subject legitimately "
        "carries several rows — one rsID resolving to several loci — so a repeat is not a "
        "duplicate). `fallback` is a second-level key used on a row that lacks the first.",
    )
    refusal: str = Field(
        description="What a hand-written cell in a machine-produced sidecar costs, and how to "
        "write one honestly if you must. Not a bar on writing — an unmarked cell is the "
        "problem, because nothing downstream can tell it from a fetched fact."
    )
    produced_by: SchemaVersions = Field(description=_PRODUCED_BY_WHY)


class TemplateResult(BaseModel):
    """A CSV template for one table kind."""

    csv: str = Field(description="The table kind.")
    content: str = Field(description="CSV text: header only, or header plus stub rows.")
    stub: bool = Field(description="Whether placeholder rows are included.")
    note: str = Field(description="What to do with it.")
    produced_by: SchemaVersions = Field(description=_PRODUCED_BY_WHY)


# --------------------------------------------------------------------------- #
# Authoring
# --------------------------------------------------------------------------- #
class ScaffoldResult(BaseModel):
    """Outcome of scaffolding a spec directory. Never overwrites."""

    spec_dir: str = Field(description="The spec directory.")
    created: list[str] = Field(description="Files created (or that would be created).")
    refused: list[str] = Field(
        description="Files left alone, each with the reason. Scaffold never overwrites."
    )
    warnings: list[str] = Field(default_factory=list, description="Advisory notes.")
    written: bool = Field(description="False when this was a dry run.")
    species_taxon: int = Field(description="The NCBI taxon id the new spec states.")
    genome_build: str = Field(description="The genome build the new spec states.")
    next_step: str = Field(description="What the author must do next.")


#: ``LintFinding.source`` for a finding this authoring layer computed itself.
OURS = "just-module-creator"
#: ``LintFinding.source`` for the compiler's or enricher's own finding, carried across as-is.
UPSTREAM = "upstream"


_ON_THIS_SURFACE = (
    "Upstream's messages are written for its CLIs. One line per `just-dna-compiler …` / "
    "`just-dna-enricher …` command they name, saying which tool here does it, or that none "
    "does and why. Ours, computed from the messages, which stay exactly as upstream wrote them."
)


class _NamesUpstreamCommands(BaseModel):
    """A result carrying upstream's text, plus what the CLI commands it names are here (F132)."""

    on_this_surface: list[str] = Field(default_factory=list, description=_ON_THIS_SURFACE)

    @model_validator(mode="after")
    def _map_cli_commands(self) -> _NamesUpstreamCommands:
        if not self.on_this_surface:
            texts = [
                *getattr(self, "errors", []),
                *getattr(self, "warnings", []),
                *getattr(self, "info", []),
            ]
            self.on_this_surface = cli_map.for_messages(texts)
        return self


class LintFinding(BaseModel):
    """One finding from a lint pass. ``level`` is load-bearing — read it."""

    row: int | None = Field(default=None, description="0-based data row, or null if table-wide.")
    column: str | None = Field(default=None, description="Column, or null if row-wide.")
    level: str = Field(description="error | warning | info.")
    message: str = Field(description="What was found.")
    source: str = Field(
        description=(
            "Which layer computed this finding: `upstream` for the compiler's own, carried "
            "across field-for-field, or `just-module-creator` for one this authoring layer "
            "computed itself. Read it before quoting a finding as the compiler's — the two "
            "have different reach, and an authoring-layer finding does not block a compile "
            "the way an upstream `error` does."
        ),
        # No default (F120): a default named the compiler, and seventeen findings our own
        # literature code computed went out under it. Every producer now says which it is.
    )
    line: int | None = Field(
        default=None,
        description=(
            "1-based line in the file, header included — the number an editor shows, so "
            "`row` and `line` legitimately differ for the same finding. null when upstream "
            "did not locate one; never inferred from `row` here."
        ),
    )
    code: str | None = Field(
        default=None,
        description=(
            "The warning code upstream named this finding with (`citation_not_open_access`, "
            "...), stable where the sentence is reworded. null when upstream gave none."
        ),
    )
    on_this_surface: str | None = Field(
        default=None,
        description=(
            "When `message` names a `just-dna-compiler …` / `just-dna-enricher …` command: "
            "which tool here does it, or that none does and why. Ours; `message` stays as "
            "upstream wrote it."
        ),
    )

    @model_validator(mode="after")
    def _map_cli_command(self) -> LintFinding:
        if self.on_this_surface is None:
            self.on_this_surface = cli_map.on_this_surface(self.message)
        return self


class LintAlteration(BaseModel):
    """A value the linter would change — or deliberately refuses to change."""

    row: int = Field(description="0-based data row.")
    column: str = Field(description="Column.")
    before: str = Field(description="Authored value.")
    after: str = Field(description="Proposed value.")
    kind: str = Field(description="normalized (applied) | derived | advisory.")
    applied: bool = Field(
        description="Whether it was applied to `normalized_csv`. False means the tool "
        "declines to write this cell for you — see `refusal`."
    )
    source: str = Field(description="What produced the suggestion.")
    refusal: str | None = Field(
        default=None, description="Why it was NOT applied. A refusal is a feature."
    )
    note: str = Field(default="", description="Extra context.")


class LintResult(BaseModel):
    """Result of linting CSV text. Writes nothing, anywhere."""

    csv: str = Field(description="The table kind.")
    rows_in: int = Field(description="Data rows inspected.")
    errors: int = Field(description="Count of error-level findings.")
    warnings: int = Field(description="Count of warning-level findings.")
    findings: list[LintFinding] = Field(description="All findings, in order.")
    alterations: list[LintAlteration] = Field(
        description=(
            "Normalizations that were applied. Often empty on a valid table — the "
            "redundancy-bearing columns arrive as `info` findings here, not as refusals. "
            "Refusals with `applied=false` come from the lookup tools."
        )
    )
    normalized_csv: str | None = Field(
        default=None,
        description=(
            "The rows as the loader reads them, or null when they hold exactly your cells "
            "(only quoting differed): write your own text then. Never invents a value. Not "
            "your input plus `alterations`: a short row comes back padded with no alteration "
            "saying so, so when this is returned, write it rather than rebuilding it."
        ),
    )


# --------------------------------------------------------------------------- #
# Validate / compile
# --------------------------------------------------------------------------- #
class ValidationReport(_NamesUpstreamCommands):
    """Pre-flight for a compile. Pass the SAME mode you intend to compile with."""

    valid: bool = Field(description="Whether the spec would compile in this mode.")
    strict: bool = Field(description="The mode this answer is for.")
    errors: list[str] = Field(description="Refusals.")
    errors_summary: dict[str, int] | None = Field(
        default=None,
        description=(
            "`errors` counted by upstream's refusal code (RM378: `VALID_ERROR_CODES`, or the "
            "warning code a strict run raised), so switch on a code, never a phrase. Empty is "
            "two answers (nothing refused, or not classified), so read it beside `errors`; "
            "null means not reported."
        ),
    )
    warnings: list[str] = Field(
        description="Not refusals — but most known traps arrive here on a green run. Read them."
    )
    warnings_summary: dict[str, int] = Field(
        default_factory=dict,
        description=(
            "`warnings` counted by upstream's warning code, as `compile_module` reports it. "
            "Empty is two answers (no warnings, or not classified), so read it beside `warnings`."
        ),
    )
    carried: list[str] | None = Field(
        default=None,
        description=(
            "The warnings no edit to the spec directory can clear. Empty is a real answer; "
            "null means unclassified, never none."
        ),
    )
    info: list[str] = Field(default_factory=list, description="Advisory notes.")
    authored_findings: list[LintFinding] = Field(
        default_factory=list,
        description=(
            "Findings THIS layer computed over the authored tables, kept out of `errors` / "
            "`warnings` / `info` so upstream's own strings stay exactly as they arrived. They "
            "do not move `valid`: the compiler would still build this module. Read them anyway "
            "— they cover shapes no compiler check can see, such as one identical "
            "`provenance_quote` across every row citing a paper."
        ),
    )
    stats: dict = Field(description="Variant/study/gene counts and table row counts.")


class AuditSignal(BaseModel):
    """One offline signal, and which of the three things it has to say.

    **`state` is three-valued and the third value is the point.** `decide` means a
    person has to choose something; `clear` means the signal computed and there is
    nothing to choose; `not_computed` means the files this reads are not here, which
    is **not** the same as nothing to decide. Collapsing the last two is how a
    question that could not be put gets presented as nothing to answer.
    """

    name: str = Field(description="Stable slug for this signal — safe to match on.")
    state: str = Field(description="decide | clear | not_computed.")
    headline: str = Field(description="One sentence. On `decide`, the choice somebody must make.")
    detail: list[str] = Field(
        default_factory=list,
        description="Per-item lines, aggregated and capped. Empty on `clear` and `not_computed`.",
    )
    why_not: str | None = Field(
        default=None,
        description="Only on `not_computed`: which file was missing or unreadable, and so what.",
    )


class ColumnFill(BaseModel):
    """How full one column of one authored table is. Data, never a decision."""

    csv: str = Field(description="The authored table.")
    column: str = Field(description="The column.")
    rows: int = Field(description="Rows in the table.")
    filled: int = Field(description="Rows where this column is non-empty after stripping.")


class DecisionStated(BaseModel):
    """A decision handed to the ledger. The host hook records it; this tool writes nothing."""

    spec_dir: str = Field(description="The module the decision is about.")
    subject: str = Field(description="What was decided about, as given.")
    verdict: str = Field(description="The decision, as given.")
    basis: str = Field(description="`read`, `recalled` or `author`.")
    recording: str = Field(
        description="`hook`: the host hook records it into `logs/trace/` at the module's next "
        "edit; `off`: JMC_TRACE=0 in this server's environment, so nothing is recorded."
    )
    approved: bool | None = Field(
        default=None,
        description="For an `author` decision: `true` the person approved the wording when "
        "asked, `false` they declined (or the question failed) and nothing is recorded, `null` "
        "no answer seen (another basis, a dismissed question, or a host that cannot ask).",
    )
    waited_s: float | None = Field(
        default=None,
        description="Seconds the question to the person stood before its answer: about zero is "
        "a host that dismissed it with nobody asked, minutes a person or an open session nobody "
        "attended. Null when no question was put, when it failed before an answer, or when "
        "the host echoed back no usable time.",
    )
    note: str = Field(description="What the record will and will not establish.")


class TracedDecision(BaseModel):
    """One stated decision from the ledger, with how its reason is known."""

    subject: str
    verdict: str
    by: str = Field(description="`agent` or `author`, as stated.")
    witness: str = Field(
        description="`anchored` (a passage verbatim in a fetched text, naming every variant the "
        "subject or reason names, at least one), `declared` (no such passage) or `recalled` "
        "(stated as recalled, not read). `anchored` is never a verdict that the passage supports "
        "the reason: read it at `passages`."
    )
    why: str = Field(description="The stated reason, verbatim.")
    because: str = Field(description="What established `witness`, or what is missing.")
    approved: bool | None = Field(
        default=None,
        description="For an `author` decision: `true` the person approved this wording inside "
        "the tool; `null` the tool did not see an approval.",
    )
    passages: list[dict] = Field(
        default_factory=list,
        description="For an anchored decision: where each passage sits (`pmid`, `sha256`, "
        "`offset`, `len`), so a reader can fetch the article, check its hash, and read the "
        "passage beside the reason. The ledger keeps no passage text.",
    )


class TracedRow(BaseModel):
    """One authored row, joined back to the provenance ledger."""

    file: str = Field(description="The authored table.")
    line: int = Field(description="The row's line in that CSV; the header is line 1.")
    row_sha256: str = Field(
        description="The hash of the row's non-empty cells, as the hook records."
    )
    written: str = Field(
        description="`recorded` (a recorded edit wrote this row), `not_recorded` (none did: "
        "written before the ledger, or by hand between sessions) or `unknown` (an edit to this "
        "file was recorded without its before-copy)."
    )
    citation: str | None = Field(
        description="For a row of the quote-bearing table: `traced`, `contradicted` or "
        "`not_traceable`. Null for a table that carries no citation. Never a verdict on the row."
    )
    why: str = Field(description="What established the state, or what is missing.")


class TraceReport(BaseModel):
    """A module's rows joined back to its provenance ledger. Offline; writes nothing."""

    spec_dir: str = Field(description="The module read.")
    ledgers: list[str] = Field(description="The ledger files read from `logs/trace/`.")
    events: dict[str, int] = Field(description="Ledger events by kind.")
    unreadable_lines: int = Field(
        description="Ledger lines that did not parse; never skipped silently."
    )
    rows: list[TracedRow] = Field(description="Every authored row, in file order.")
    decisions: list[TracedDecision] = Field(
        default_factory=list, description="Every stated decision in the ledger, in order."
    )
    counts: dict[str, int] = Field(
        description="Rows of the quote-bearing table by citation state, and all rows by `written`."
    )
    questions_answered: int = Field(
        default=0,
        description="Questions the person answered through the host's question tool, as the "
        "ledger counted them. Their words are never kept, and a question names no module.",
    )
    questions_unread: int = Field(
        default=0, description="Answered questions whose answers the hook could not count."
    )
    author_decisions: int = Field(
        default=0, description='Decisions recorded as the person\'s (`basis="author"`).'
    )
    scope: str = Field(description="What this join establishes and what it does not.")
    next_step: str = Field(description="What to do with the result.")


class AuditReport(BaseModel):
    """What an offline curation pass would otherwise have had to compute by hand.

    **This reports and never repairs, and it is a decision list rather than a
    findings dump.** A disagreement is not a defect report: several of these signals
    have honest explanations, and a module that raises one is out of date or
    undeclared, not broken. Nothing here moves whether the module compiles.
    """

    spec_dir: str
    decisions: list[AuditSignal] = Field(
        description="Signals where somebody has to choose. This is the list to read first."
    )
    clear: list[AuditSignal] = Field(
        description="Signals that computed and found nothing to decide."
    )
    not_computed: list[AuditSignal] = Field(
        description=(
            "Signals whose input files are absent or unreadable. **Not a pass.** Each carries "
            "`why_not`, because a check that could not run is not a check that ran clean."
        )
    )
    fill: list[ColumnFill] = Field(
        default_factory=list,
        description=(
            "Per-column fill counts for every authored table present. Data rather than a "
            "signal: nobody has to decide anything about a count, and a person reading one "
            "decides something, which is theirs. Empty when `fill=false`."
        ),
    )
    note: str = Field(
        description="What this pass is and, more importantly, what it is not evidence of."
    )


class CompileReport(_NamesUpstreamCommands):
    """Outcome of a compile: parquet artifact + manifest.json."""

    success: bool = Field(description="Whether the artifact was written.")
    output_dir: str | None = Field(default=None, description="Where the artifact landed.")
    errors: list[str] = Field(description="Refusals.")
    errors_summary: dict[str, int] | None = Field(
        default=None,
        description=(
            "`errors` counted by upstream's refusal code (RM378: `VALID_ERROR_CODES`, or the "
            "warning code a strict run raised), so switch on a code, never a phrase. Empty is "
            "two answers (nothing refused, or not classified), so read it beside `errors`; "
            "null means not reported."
        ),
    )
    warnings: list[str] = Field(description="Read these — a green compile is not a correct module.")
    warnings_summary: dict[str, int] = Field(
        default_factory=dict,
        description=(
            "`warnings` counted by kind, on upstream's own closed code vocabulary. **Empty is "
            "two different answers** — no warnings at all, or a compiler that did not classify "
            "them — so read it beside `warnings`. One code names one finding and one "
            "remediation, so this is what to switch on rather than matching a phrase."
        ),
    )
    carried: list[str] | None = Field(
        default=None,
        description=(
            "The warnings **no edit to the spec directory can clear**: a limit of this tier or a "
            "fact of a source. Empty is a real answer and means every warning is somebody's to "
            "act on. **null means unclassified**, not none — a compiler that did not classify "
            "cannot say what is carried, and reading null as an empty list turns 'nobody asked' "
            "into 'nothing is carried'."
        ),
    )
    actionable: list[str] | None = Field(
        default=None,
        description=(
            "`warnings` minus `carried` — what the author still owes. Derived here rather than "
            "read off the manifest, because this tool prepends warnings of its own about the "
            "arguments you passed, which are actionable and which no compiler can know about. "
            "null whenever `carried` is null, for the same reason."
        ),
    )
    stats: dict = Field(description="Counts from the compile.")
    artifact_digest: str | None = Field(
        default=None, description="Merkle root over the artifact files: its content identity."
    )
    content_signature: str | None = Field(
        default=None, description="Signature of the raw authored data."
    )
    toolchain: dict[str, str] | None = Field(
        default=None,
        description="The library releases that wrote the artifact's bytes (the manifest's "
        "`compilation.toolchain`). A different polars moves `artifact_digest` with no authored "
        "change; `compare_to_published` shows the published version's. null = not recorded.",
    )
    built_with: dict[str, str] = Field(
        default_factory=dict,
        description="The plugin and just-dna releases (format, compiler, enricher) this server "
        "compiled with, read when it started. `toolchain` names only polars and python; this "
        "names the rest. Your own environment's versions say nothing about it: the compile runs "
        "in the plugin's. The artifact's manifest carries the plugin's half as "
        "`compilation.compiled_by`.",
    )
    resolution_signature: str | None = Field(default=None, description="Signature of resolution.")
    fully_resolved: bool | None = Field(
        default=None,
        description="Whether every row reached a coordinate. Read `resolution_subjects` beside "
        "it: over an empty list this is vacuously true, not evidence of anything.",
    )
    resolution_subjects: int | None = Field(
        default=None,
        description="The denominator `fully_resolved` quantifies over, counted AFTER rsID "
        "expansion. `0` beside `fully_resolved: true` means nothing was resolved because there "
        "was nothing to resolve. **null is not 0** — it means this compiler did not count.",
    )
    positional_rows: int | None = Field(
        default=None,
        description="Rows on the positional/PGx side. **null is not 0**: `0` says the module has "
        "none, null says nothing counted them.",
    )
    resolution_misses: dict[str, str | None] | None = Field(
        default=None,
        description="Unplaced rsIDs whose miss was answered on the module's build (just-dna 0.12, "
        "RM507), each naming the dbSNP history release that missed, or null where the snapshot "
        "missed with no history read. A reverse restores them. Empty means no such answer; null "
        "means this compiler did not record any.",
    )
    scoring: dict | None = Field(
        default=None,
        description="The manifest's `scoring` block (just-dna 0.12, RM542), as upstream wrote it: "
        "`bound_models` per pgs_id (whether the model is the Catalog's own, `scoring_digest`, "
        "`effective_signature`, counts of redundant and altered terms), `analytic_models`, "
        "`catalog_terms_signature`. Null when the module carries no prediction model.",
    )
    positional_rows_placed: int | None = Field(
        default=None,
        description="How many of `positional_rows` actually join to a VCF. Complete is "
        "`placed == rows` — two parts, deliberately not a ratio. Placed means a coordinate, "
        "not a reference base: a haplotype row with a null `ref` counts as placed "
        "(`audit_module`'s haplotype_sites_without_ref).",
    )
    expanded_keys: int | None = Field(
        default=None,
        description="Authored keys that resolved onto more than one locus. Expansion is expected "
        "and correct; deleting rows to suppress it is not.",
    )
    expanded_rows: int | None = Field(
        default=None,
        description="Rows those keys became. `expanded_rows - expanded_keys` is NOT the "
        "unmatchable-row count — that needs a number the manifest does not carry.",
    )
    files: list[str] = Field(default_factory=list, description="Artifact file names.")
    next_step: str | None = Field(
        default=None,
        description="Ours, beside upstream's refusal: how to repair it with the tools here, when "
        "the refusal names a remedy this tool does not take. null otherwise.",
    )


class ClosureResult(BaseModel):
    """Outcome of declaring a module's authoring phase finished.

    Closing is the one thing in the pipeline no check does for you. A record
    stamped by whatever happened to pass says only that something ran; this says
    a person decided the module was done, over the exact authored bytes.
    """

    closed: bool = Field(description="Whether the closure was written.")
    spec_dir: str = Field(description="The spec directory.")
    path: str | None = Field(
        default=None, description="The verification.json the closure was written into."
    )
    module_hash: str | None = Field(
        default=None,
        description="Hash of module_spec.yaml plus the authored CSVs as they stand. Edit any of "
        "them and this moves, the compiler drops the closure, and the module is open again.",
    )
    signed: bool = Field(
        default=False,
        description="False means change-evident but not attributed: it records that someone "
        "closed the module, not which party did.",
    )
    dropped_checks: list[str] = Field(
        default_factory=list,
        description="Check records attested over different bytes, dropped as no longer binding. "
        "Re-run those checks against the closed module.",
    )
    errors: list[str] = Field(default_factory=list, description="Why the close was refused.")
    errors_summary: dict[str, int] | None = Field(
        default=None,
        description=(
            "`errors` counted by upstream's refusal code (RM378: `VALID_ERROR_CODES`, or the "
            "warning code a strict run raised), so switch on a code, never a phrase. Empty is "
            "two answers (nothing refused, or not classified), so read it beside `errors`; "
            "null means not reported."
        ),
    )
    warnings: list[str] = Field(
        default_factory=list,
        description="Advisory. Closing deliberately does NOT refuse on warnings — an unresolved "
        "rsID is a legitimate state to call finished.",
    )


class SignatureResult(BaseModel):
    """The content signature of the authored data tables — no compile, no network."""

    spec_dir: str = Field(description="The spec directory.")
    content_signature: str = Field(description="sha256:… over the rows of the tables in `covers`.")
    covers: list[str] = Field(
        default_factory=list,
        description="The tables hashed, as upstream's `spec_tables` reads them.",
    )
    outside: list[str] = Field(
        default_factory=list,
        description="Spec files present here that the signature does not read; they can "
        "change under one signature.",
    )
    note: str = Field(description="What this signature does and does not cover.")


class VerifyResult(BaseModel):
    """Integrity verification of a compiled artifact."""

    verified: bool = Field(description="Whether every file in `checked` hashed as recorded.")
    module_dir: str = Field(description="The artifact directory.")
    artifact_digest: str | None = Field(default=None, description="The recomputed digest.")
    canonical_id: str | None = Field(
        default=None,
        description="namespace/name@version, as the manifest says; in no hash, so not verified.",
    )
    signature_checked: bool = Field(
        description="True only when a signature was compared with the key given. False means "
        "the signature was NOT checked: no key, no signature, or a failure before that step."
    )
    checked: list[str] = Field(
        default_factory=list, description="What was re-hashed, each part with its count."
    )
    not_checked: dict[str, str] = Field(
        default_factory=dict,
        description="What the manifest records that was not hashed here, part → why.",
    )
    message: str = Field(description="Verdict or the first failure.")


# --------------------------------------------------------------------------- #
# Lookups (network, read-only, never write an authored cell)
# --------------------------------------------------------------------------- #
# --------------------------------------------------------------------------- #
# Thick or thin: where a snapshot-backed answer came from  (RM30)
# --------------------------------------------------------------------------- #
class RouteInfo(BaseModel):
    """Who answered, and why — on every tool that can be answered two ways.

    **This exists because `never silently fall back` needs somewhere to land.** The
    caller cannot see that the source differed, and "the registry had no snapshot
    either, so this went to the live service" is a different answer from "this came off
    a local snapshot" even when the two values agree.
    """

    answered_by: str = Field(
        description=(
            "`local` — a snapshot on this machine served it. `registry` — the caching "
            "proxy did. `local_online_after_registry_miss` — the proxy had no snapshot "
            "either and this fell through to the live service, which is the slow metered "
            "path and the one worth knowing about. `unrouted` — no snapshot lane is "
            "involved, so there was nothing to decide."
        )
    )
    lanes_needed: list[str] = Field(
        default_factory=list,
        description="Which snapshot lanes this answer depends on. Empty means its "
        "sources publish no snapshot, so it is online wherever it runs.",
    )
    lanes_local: list[str] = Field(
        default_factory=list, description="Which of those this machine actually holds."
    )
    why: str = Field(description="The decision in a sentence, including what was missing.")
    offline: bool = Field(
        description="Whether the offline ceiling applied. Offline outranks routing: "
        "going to the proxy is egress, so an offline run never does."
    )
    target: str | None = Field(
        default=None,
        description="Which instance answered, when one did. Null when nothing was routed.",
    )


class ProxyCost(BaseModel):
    """What a proxied answer spent of the deployment's upstream budget.

    **An empty `charged` is the product, not a missing value.** It is what teaches a
    caller which of their traffic is free — without it, "you are being throttled" has
    two opposite histories with opposite remedies, and `limit` is the sibling that
    separates them.
    """

    charged: dict[str, int] = Field(
        default_factory=dict,
        description="Requests charged per upstream. **Empty means the answer was free** "
        "— served from the deployment's own snapshots at no egress to anyone.",
    )
    limit: str | None = Field(
        default=None,
        description="The allowance the charge is metered against, as the deployment "
        "states it. **Read it beside `charged`, because `charged` alone has two "
        "opposite histories** — free because it was served from a snapshot, or "
        "throttled. gnomAD's is ten per sixty seconds and it sells no key at any price, "
        "so there is nothing to top up: the remedy is a provisioned snapshot.",
    )
    waited_seconds: float = Field(
        default=0.0,
        description="How long the deployment's pace gate held this call before letting "
        "it through. Zero on a snapshot-served answer.",
    )
    served_from: list[str] = Field(
        default_factory=list,
        description="Which of the deployment's lanes served it, by lane name. Never a "
        "filesystem path — the proxy maps those out deliberately.",
    )
    remedy: str | None = Field(
        default=None,
        description="What to do if this is being throttled, per upstream. Null when "
        "nothing was charged.",
    )


class RsidAlleleIdsModel(BaseModel):
    """The ClinGen allele ids LitVar's position node lists for an rsID (RM151)."""

    source: str = Field(
        default="litvar",
        description="Who answered: NCBI's LitVar2, asked live whatever `route` says of the rest.",
    )
    state: str = Field(
        description="listed | indexed_without_ids (a node that lists none) | not_indexed "
        "(no node for this rsID) | unchecked (nothing established; `reason` says why)."
    )
    caids: list[str] | None = Field(
        description="The CAIDs the node lists, sorted. Empty when LitVar answered with none; "
        "null when unchecked. Which ALT each id is, LitVar does not say."
    )
    node_id: str | None = Field(default=None, description="The LitVar node read, verbatim.")
    reason: str | None = Field(
        default=None,
        description="Why unchecked: offline, no_rsid (a coordinate key), index_unreachable, "
        "index_retired.",
    )
    refusal: str = Field(description="Why these ids are not a value to write.")


class RegionVariantRow(BaseModel):
    """One ALT the Ensembl snapshot records in a window, spelled as `lookup_variant` does."""

    rsid: str | None = Field(description="The snapshot record's identifier; null if it has none.")
    chrom: str
    start: int = Field(description="1-based GRCh38 position of the trimmed allele pair.")
    ref: str
    alt: str = Field(description="One ALT; a record with several ALTs gives one row each.")


class RegionSearch(BaseModel):
    """The Ensembl snapshot's records in a GRCh38 window: candidates to check, not cells."""

    gene: str | None = Field(
        default=None, description="The symbol asked for, when the window came from a gene."
    )
    mane_status: list[str] = Field(
        default_factory=list,
        description="The MANE rows the gene's span was taken from (e.g. `MANE Select`); empty "
        "for a window given by coordinates.",
    )
    chrom: str
    start: int = Field(description="The window's first base, 1-based, inclusive.")
    end: int = Field(description="The window's last base, 1-based, inclusive.")
    rows: list[RegionVariantRow]
    limit: int
    truncated: bool = Field(
        description="True when more records lie in the window than `limit`: the rows are its first "
        "part in position order, never the whole window; `next_step` names the call for the rest."
    )
    route: RouteInfo
    next_step: str | None = None


class VariantLookup(BaseModel):
    """What is known about one variant — and what of it stays the author's to write."""

    rsid: str | None = Field(default=None, description="The queried/current rsID.")
    rsid_state: str | None = Field(
        default=None,
        description="dbSNP's state for the rsID in the enricher's own words (`RsidStatus.state`: "
        "live, merged, withdrawn, absent), or null if unchecked.",
    )
    rsid_live_asked: bool | None = Field(
        default=None,
        description="Whether `rsid_state` came from a live dbSNP batch: true a completed one, "
        "false the batch failed and the dbSNP history lane answered instead (an outage), null "
        "no live batch was asked (an offline lookup). The same state from opposite histories. "
        "True does not mean a request went out: the answer store may have replayed a stored "
        "batch under a pinned release, and `answer_usage` says which (`live=0`).",
    )
    rsid_replayed: bool | None = Field(
        default=None,
        description="Whether the answer store replayed this rsID's dbSNP answer (true) or "
        "esummary answered it live (false); null when no live batch completed or the source "
        "cannot say. Read with `rsid_live_asked`.",
    )
    source: str | None = Field(
        default=None,
        description="The resolution link that supplied `loci` (e.g. `cache`, `dbsnp`, "
        "`clinvar`); other links may still appear in `checked`. Null when nothing placed it.",
    )
    loci: list[dict] = Field(
        description="{chrom, start, ref, alts} per mapping. `start` is the 1-based VCF "
        "position — paste it, never convert it. More than one locus means the rsID is "
        "paralogous or pseudoautosomal."
    )
    rsid_candidates: list[str] = Field(
        default_factory=list,
        description="The rsIDs at a position key. Keyed by a position, this is the answer: "
        "`rsid` stays null and `loci` empty, by upstream's design; re-ask by one as `rsid=` "
        "for its loci. More than one means the position is shared.",
    )
    clin_sig: list[dict] = Field(default_factory=list, description="ClinVar significance records.")
    populations: list[dict] = Field(default_factory=list, description="gnomAD frequencies.")
    vrs_id: str | None = Field(default=None, description="ga4gh:VA.… when mintable.")
    findings: list[LintFinding] = Field(default_factory=list, description="Notes and warnings.")
    withheld: list[LintAlteration] = Field(
        default_factory=list,
        description="Values deliberately NOT written for you, each with its reason. "
        "Read the allele pair here to decide a genotype yourself.",
    )
    checked: list[str] = Field(
        default_factory=list,
        description="Lanes or live sources that answered the coordinate question, by name. "
        "Not per question: an rsID key can return ClinVar calls with only `ensembl` here, and "
        "`clinvar` on a position key means ClinVar placed the position. Whether `clin_sig` was "
        "asked is in `findings`.",
    )
    offline: bool = Field(description="Whether this ran cache-only.")
    rsid_current: str | None = Field(
        default=None,
        description="Where a merged rsID now lives. Null when the id is current, "
        "withdrawn, or was not checked — three different reasons for one null, so read "
        "`rsid_state` beside it.",
    )
    rsid_warning_code: str | None = Field(
        default=None,
        description="The code of the enricher's rsID warning (a placed-but-withdrawn id, a "
        "history disagreeing with the live answer); its sentence is in `findings`. Null for "
        "no warning or an rsID not checked: read `rsid_state` beside it.",
    )
    rsid_source_release: str | None = Field(
        default=None,
        description="The dbSNP history release that classified the rsID, when that lane "
        "did. Null when no history release answered or the rsID was not checked: read "
        "`rsid_state` beside it.",
    )
    rsid_history_targets: list[str] | None = Field(
        default=None,
        description="Where dbSNP history says a merged rsID ended up; more than one is a "
        "split. `[]` means none reported; null that the rsID was not checked.",
    )
    pubmind: list[dict] = Field(
        default_factory=list,
        description="PubMind's literature-derived records at each resolved allele — "
        "every PVID rather than one winner. Empty means no record, or that the lane was "
        "not consulted; `route` says which.",
    )
    ambiguous: bool | None = Field(
        default=None,
        description="Whether the answer is not unique — several genuinely distinct "
        "places, or one place spelled twice. Null when `ambiguity=false`, so the "
        "question was not put.",
    )
    route: RouteInfo | None = Field(
        default=None,
        description="**Who answered, and why.** Null only on a toolchain that predates "
        "routing. Read `answered_by` before trusting an empty list: "
        "`local_online_after_registry_miss` means no snapshot served this at all.",
    )
    cost: ProxyCost | None = Field(
        default=None,
        description="What a proxied answer spent, when one was proxied. Null when this "
        "was answered locally, and an **empty `charged` inside it means free** — those "
        "are different facts.",
    )
    routes: dict[str, dict] | None = Field(
        default=None,
        description="Per lane read remotely rather than from a snapshot on the answering "
        "host: `route` (`hf`, `proxy`), `release`, `revision` (the hub commit), "
        "`served_from`. Null when no lane was read remotely.",
    )
    clingen_alleles: RsidAlleleIdsModel | None = Field(
        default=None,
        description="With `allele_ids=true`: the CAIDs LitVar lists for the rsID. "
        "Null when not asked.",
    )
    answer_usage: list[str] = Field(default_factory=list, description=ANSWER_USAGE)


class CitationLookup(BaseModel):
    """Whether a citation exists, and **which paper it actually names**.

    PMIDs are densely allocated, so a recalled 8-digit number is usually a real
    record for a *different* paper and comes back `pmid_exists=true`. Existence
    therefore never settles identity — `title` does. Compare the title against the
    paper you meant; if they disagree, the id is wrong however true
    `pmid_exists` is.
    """

    pmid: str | None = Field(default=None, description="The PMID.")
    doi: str | None = Field(default=None, description="The DOI.")
    pmid_exists: bool | None = Field(
        default=None, description="null means UNCHECKED, which is not the same as false."
    )
    doi_exists: bool | None = Field(default=None, description="null means unchecked.")
    registry_doi: str | None = Field(default=None, description="The DOI PubMed records.")
    pmcid: str | None = Field(default=None, description="PMC id, when open access.")
    open_access: bool | None = Field(default=None, description="null means unchecked.")
    abstract_available: bool | None = Field(
        default=None,
        description=(
            "Whether Europe PMC holds an abstract — it returns one for paywalled records too. "
            "null means unchecked."
        ),
    )
    title: str | None = Field(
        default=None,
        description=(
            "The title of the record this id actually names — the field that decides identity. "
            "Read it and compare against the paper you meant. null means unchecked, not "
            "'no such paper'."
        ),
    )
    journal: str | None = Field(default=None, description="Journal name. null means unchecked.")
    year: str | None = Field(default=None, description="Publication year. null means unchecked.")
    first_author: str | None = Field(
        default=None, description="First author. null means unchecked."
    )
    findings: list[LintFinding] = Field(default_factory=list, description="Notes and warnings.")
    withheld: list[LintAlteration] = Field(
        default_factory=list,
        description=(
            "Values shown but NOT written, each with its refusal. PubMed's DOI arrives here "
            "rather than as a cell to paste: `doi` is redundancy-bearing, so filling it from the "
            "record that supplied the PMID makes the DOI cross-check compare a source with itself."
        ),
    )
    answer_usage: list[str] = Field(default_factory=list, description=ANSWER_USAGE)


class IdentifierStatus(BaseModel):
    """Currency of one gene symbol or trait CURIE."""

    identifier: str = Field(description="What was asked about.")
    kind: str = Field(description="gene | trait.")
    state: str = Field(description="e.g. approved | retired | current | obsolete | unknown.")
    current: str | None = Field(default=None, description="The replacement, when retired.")
    label: str | None = Field(default=None, description="Human-readable label.")
    consider: list[str] | None = Field(
        default=None,
        description="For an obsolete trait, the CURIEs its record says to consider, in the "
        "record's order: candidates to review, never a successor, so never in `current`. "
        "Empty when the record names none; null for a gene, which has no such field.",
    )


class TraitTerm(BaseModel):
    """One ontology term a name search returned. A candidate, never a choice."""

    curie: str = Field(
        description="The term's id as `trait_efo_id` takes it, e.g. `OBA_VT0005372`."
    )
    label: str | None = Field(default=None, description="The ontology's label for it.")
    ontology: str | None = Field(default=None, description="The defining ontology's prefix.")
    state: str = Field(description="current | obsolete.")
    description: str | None = Field(default=None, description="The ontology's definition, if any.")
    replaced_by: str | None = Field(
        default=None,
        description="For an obsolete term, the successor its record names as replaced-by, "
        "the one field upstream reads; the successor's own state is not asked. Null with "
        "`replacement_checked: obsolete` means that field is empty, not that the record is a "
        "dead end: it may still name terms to consider, candidates this answer does not "
        "carry. With `unchecked`, the question could not be put.",
    )
    replacement_checked: str | None = Field(
        default=None,
        description="The obsolete term's own state, as upstream answered when asked for its "
        "successor (`obsolete`, or `unchecked` when it could not be asked): it says the "
        "question was put, and nothing of the successor's state. Null on a current term.",
    )


class TraitTermSearch(BaseModel):
    """Candidates for a trait name, current and obsolete kept apart."""

    query: str = Field(description="The name searched.")
    ontologies: list[str] = Field(description="The ontologies searched.")
    current: list[TraitTerm] | None = Field(
        description="Current terms in OLS4's relevance order. Null means the search could not "
        "run, never that nothing matched."
    )
    obsolete: list[TraitTerm] | None = Field(
        description="Obsolete terms, each with the successor its record names. Null means the "
        "search could not run."
    )
    current_found: int | None = Field(
        default=None, description="How many current terms matched in all, beyond `limit`."
    )
    obsolete_found: int | None = Field(
        default=None, description="How many obsolete terms matched in all, beyond `limit`."
    )
    failures: list[str] = Field(
        default_factory=list, description="Which half could not be asked, and why."
    )
    next_step: str = Field(description="What to do with the candidates.")


class OldAssemblyRecovery(BaseModel):
    """Which rs-number GRCh37 dbSNP records at one old (hg19) coordinate. Advisory; nothing is
    written."""

    chrom: str = Field(description="The GRCh37 chromosome asked about.")
    start: int = Field(description="The GRCh37 1-based position asked about, as given.")
    ref: str | None = Field(default=None, description="The `ref` the match was narrowed by.")
    alts: str | None = Field(default=None, description="The alts the match was narrowed by.")
    outcome: str = Field(
        description="Upstream's verdict, verbatim: `recovered` (one rs-number), `ambiguous` "
        "(several, reported and never picked), `none` (dbSNP records nothing starting here), "
        "`place_unknown` (the service has no such contig or position, so nothing is said "
        "about dbSNP), `unchecked` (the service could not be asked) or `skipped_offline`: "
        "neither of the last two is an empty answer."
    )
    rsids: list[str] = Field(
        default_factory=list, description="Every rs-number that starts exactly here."
    )
    candidates: list[dict[str, Any]] = Field(
        default_factory=list, description="The service's records behind `rsids`."
    )
    starting_here: list[dict[str, Any]] = Field(
        default_factory=list,
        description="Records starting at this position with other alleles than asked: shown "
        "for comparison, never candidates. A near miss here is often a spelling to re-check.",
    )
    service_error: str | None = Field(
        default=None,
        description="The GRCh37 service's own error for a place it does not have, when it "
        "gave one (beside `place_unknown`).",
    )
    message: str = Field(description="Upstream's own reading of the outcome, verbatim.")
    next_step: str | None = Field(
        default=None,
        description="Ours, beside upstream's: what a `none` or an ambiguity asks next. A `none` "
        "for an indel is not absence, since Ensembl may anchor its record a base away.",
    )
    answer_usage: list[str] = Field(default_factory=list, description=ANSWER_USAGE)


class IdentifierTally(BaseModel):
    """How many identifiers of one kind were asked about, and how many came back clean.

    Every number here is produced by counting the verdicts, so it cannot disagree with
    the records — and **null is not zero**. Null means this half was not asked: either
    ``check_genes`` / ``check_traits`` was off, or the check did not apply to this module
    at all. ``0`` means it WAS asked and the spec carries none of this kind.
    """

    checked: int | None = Field(
        default=None,
        description="Identifiers of this kind the check asked about. **null is not 0**: null "
        "means this half was never asked, `0` means it was asked and there were none.",
    )
    clean: int | None = Field(
        default=None,
        description="How many came back current — `approved` for a gene, `current` for a trait. "
        "Anything else counts as flagged, INCLUDING a state that means the check could not run "
        "(a trait whose prefix this check cannot resolve): a check that did not run is not a "
        "check that passed, so it is never counted clean.",
    )
    flagged: int | None = Field(
        default=None,
        description="`checked` minus `clean` — the ones whose records are always returned, "
        "whatever `detail` says. Read `stale` for the one-line summary of each.",
    )


class IdentifierReport(BaseModel):
    """Currency of every gene symbol and trait CURIE in a spec.

    Writes no authored cell. It does write `verification.json` — an attestation
    that the question was put, never a value. See `tools/checks.py`.

    **The verdict fields come first and the rosters come last, on purpose.** A clean
    run on a real module has hundreds of records saying `approved`, and by default
    they are not returned at all — the counts in `gene_tally` / `trait_tally` say how
    many agreed, and `genes` / `traits` carry only what did not. Pass `detail=true`
    for the full roster.
    """

    spec_dir: str = Field(description="The spec directory.")
    gene_tally: IdentifierTally = Field(
        default_factory=IdentifierTally,
        description="Counts for the gene half. Read this instead of `len(genes)`: on a default "
        "run `genes` holds only the flagged records, so its length is not what was checked.",
    )
    trait_tally: IdentifierTally = Field(
        default_factory=IdentifierTally,
        description="Counts for the trait half, on the same terms as `gene_tally`.",
    )
    stale: list[str] = Field(description="Identifiers needing attention, summarised.")
    gene_locus_conflicts: list[str] = Field(
        default_factory=list,
        description=(
            "Rows whose `gene` sits on a different chromosome than the row's own variant. "
            "**Read these even when every identifier is current** — the relationship is false "
            "while both halves are individually true, so nothing else catches it. It is the "
            "signature of a generated row: a real gene symbol beside an invented rsID, which "
            "resolves anyway because dbSNP is dense. Reported rather than corrected, and for a "
            "reason no policy change reaches: **which half is wrong is not something a lookup "
            "can know.** Fixing the gene and fixing the rsID produce different modules."
        ),
    )
    gene_locus_check_skipped: str | None = Field(
        default=None,
        description=(
            "Why the gene/chromosome comparison did not run, or null when it did. An empty "
            "`gene_locus_conflicts` means 'nothing disagreed' ONLY when this is null — "
            "otherwise it means the comparison never happened, which is not a pass."
        ),
    )
    attested: bool = Field(
        default=False,
        description=(
            "Whether this run wrote a record into `verification.json`. The record says the "
            "checks RAN and over how many rows — it is not a verdict, and a module carrying "
            "one is not thereby a module whose identifiers are current. False is never a "
            "failure on its own: read `attestation_note` for which of the two reasons it is."
        ),
    )
    attestation_note: str | None = Field(
        default=None,
        description=(
            "Why no record was written, or null when one was. Two different facts arrive "
            "here and a caller must not merge them: the check did not APPLY (no variants.csv, "
            "so there was no gene or trait to have an opinion about — not a skip), or the "
            "check ran and only the write failed, in which case the findings above stand."
        ),
    )
    detail: bool = Field(
        default=False,
        description=(
            "Which shape the two rosters below are in — echoed rather than inferred. False: "
            "`genes` and `traits` carry the flagged records only, and the clean ones were "
            "withheld (`clean` in each tally counts them). True: every record, clean ones "
            "included. Nothing else about the answer changes with it."
        ),
    )
    genes: list[IdentifierStatus] = Field(
        default_factory=list,
        description="Gene symbol verdicts — the flagged ones only unless `detail` is true. An "
        "empty list on a default run means nothing disagreed, which `gene_tally` quantifies; on "
        "`detail=true` it means no genes were asked about at all.",
    )
    traits: list[IdentifierStatus] = Field(
        default_factory=list,
        description="Trait CURIE verdicts, on the same terms as `genes`.",
    )
    pgs_tally: IdentifierTally = Field(
        default_factory=IdentifierTally,
        description="Counts for the PGS Catalog half, on the same terms as `gene_tally`. "
        "A `pgs_id` is `known`, `malformed` or `unrecognised` — and **`unrecognised` is the "
        "Catalog saying it holds no score under that accession**, which is a different claim "
        "from a typo.",
    )
    pgs: list[IdentifierStatus] = Field(
        default_factory=list,
        description="PGS accession verdicts, on the same terms as `genes`. `label` carries the "
        "score's name where the Catalog served one.",
    )
    pgs_drift: list[str] = Field(
        default_factory=list,
        description=(
            "Authored cells that disagree with what the Catalog now publishes — one line per "
            "field, naming both values. **Not applied**, and the reason is the one that governs "
            "every cross-check here: the Catalog may have been re-released since the row was "
            "written, so which side is right is not something a lookup can know. Two authored "
            "columns are deliberately never compared, because the Catalog publishes no "
            "counterpart to drift them against."
        ),
    )
    pgs_release: str | None = Field(
        default=None,
        description="The Catalog release the answers came from, or null when the half did not "
        "run. It is what makes a drift line re-checkable later.",
    )
    pgs_check_skipped: str | None = Field(
        default=None,
        description=(
            "Why the PGS half did not run, or null when it did. **An empty `pgs` list means "
            "'nothing to check' ONLY when this is null** — otherwise the accessions were never "
            "put to the Catalog, which is not a pass. It is separate from the gene and trait "
            "halves on purpose: an outage at the Catalog says nothing about HGNC or OLS4, and "
            "whatever was answered before it stopped is kept rather than discarded."
        ),
    )
    next_step: str | None = Field(
        default=None,
        description=(
            "Set when the gene/chromosome comparison did not run: what gives it the chromosome "
            "it reads. Null when the comparison ran."
        ),
    )
    tables_read: list[str] = Field(
        default_factory=list,
        description="The authored tables the gene, trait and pgs_id rosters were read from. "
        "The check is only as wide as this list.",
    )
    tables_unreadable: dict[str, str] = Field(
        default_factory=dict,
        description="Tables present but unparseable, with the reason: ids they carry went "
        "unchecked. Empty when every present table was read.",
    )


# --------------------------------------------------------------------------- #
# Literature discovery (network, read-only, never writes an authored cell)
# --------------------------------------------------------------------------- #
class SourceStatus(BaseModel):
    """What one source did — the field to read before believing an empty result."""

    source: str = Field(description="pubmed | europepmc | semanticscholar | preprints | unpaywall.")
    queried: bool = Field(
        description=(
            "False means never asked: excluded by policy, missing credential, or not requested."
        )
    )
    results: int | None = Field(
        default=None,
        description=(
            "How many it returned. **null means the source could not answer** — a timeout, a "
            "rate limit, an outage. NEVER 0 for that case: 0 is reserved for a source that "
            "genuinely answered with nothing, and an author acts differently on each."
        ),
    )
    reason: str | None = Field(
        default=None, description="Why it was not asked, or how it failed. null when it answered."
    )
    rate_limited: bool = Field(default=False, description="The source asked us to slow down.")


class SourceLicenseNote(BaseModel):
    """A literature source consulted, and where its licence lives instead of `licensing.csv`.

    Deliberately carries no `license`, `commercial_use` or `share_alike`: pointing
    at the terms is help, asserting them is a guess, and `declared_use` is a
    licence position only the author can take. Upstream's `TERMS_BY_SOURCE` has no
    entry for any literature service and will not (RM46): the terms are per article.
    """

    source: str = Field(description="The literature service consulted, e.g. `pubmed`.")
    layer: str = Field(
        description="Always `literature`; a layer that takes no licensing.csv row (RM46)."
    )
    terms_url: str | None = Field(default=None, description="Where to read the terms.")
    stateable_upstream: bool = Field(
        description="Whether `licensing.TERMS_BY_SOURCE` can state this source's terms today."
    )
    note: str = Field(
        description="Where the article's terms live, and what to read before quoting."
    )


class LiteratureCandidate(BaseModel):
    """One paper a search found. A candidate to *read*, never a row to paste."""

    pmid: str | None = Field(default=None, description="PubMed id, when the record has one.")
    pmcid: str | None = Field(default=None, description="PMC id, when open access.")
    doi: str | None = Field(
        default=None,
        description=(
            "An addressing key, NOT a cell to author. `doi` is redundancy-bearing; see `withheld`."
        ),
    )
    arxiv_id: str | None = Field(default=None, description="arXiv id, for a preprint.")
    title: str | None = Field(
        default=None,
        description="**The point of a search** — how you tell this paper from another.",
    )
    authors: list[str] = Field(default_factory=list, description="As the source spells them.")
    year: int | None = Field(default=None, description="Publication year.")
    venue: str | None = Field(default=None, description="Journal or repository.")
    abstract: str | None = Field(default=None, description="When the source returned one.")
    citation_count: int | None = Field(
        default=None, description="null means the source did not say."
    )
    is_open_access: bool | None = Field(default=None, description="null means unchecked.")
    preprint: bool | None = Field(
        default=None,
        description=(
            "True means **not peer-reviewed and no PMID** — so it cannot ground a studies.csv row "
            "on its own, since `pmid` is required there. It may still inform a hedged conclusion."
        ),
    )
    url: str | None = Field(default=None, description="Where the source points.")
    found_in: list[str] = Field(
        default_factory=list, description="Every source that returned this paper."
    )
    rank: dict[str, int] = Field(
        default_factory=dict,
        description=(
            "Each source's own 1-based position for it. Deliberately NOT combined into one score: "
            "a synthesized rank is a convention with no source behind it, and it invites citing "
            "the top hit without reading it."
        ),
    )


class LiteratureSearchResult(BaseModel):
    """Papers matching a question, plus an honest account of who was asked."""

    query: str = Field(description="What was searched for.")
    papers: list[LiteratureCandidate] = Field(
        description="Merged across sources, deterministic order."
    )
    sources: list[SourceStatus] = Field(
        description="One per source. **Read this before believing an empty `papers`.**"
    )
    withheld: list[LintAlteration] = Field(
        default_factory=list,
        description="Values shown but not written — the DOI of each candidate, with its refusal.",
    )
    findings: list[LintFinding] = Field(default_factory=list, description="Notes and warnings.")
    licensing: list[SourceLicenseNote] = Field(
        default_factory=list,
        description=(
            "Per literature source: why it takes no licensing.csv row, and where its terms live."
        ),
    )


class OpenAccessLocation(BaseModel):
    """One place a paper may legally be read."""

    url: str = Field(description="Where it is.")
    version: str | None = Field(default=None, description="publishedVersion | acceptedVersion | …")
    license: str | None = Field(
        default=None,
        description=(
            "The **article's** licence (cc-by, cc-by-nc, bronze…), which is what decides whether a "
            "quote may travel inside a module you publish. null means the host did not say."
        ),
    )
    host_type: str | None = Field(default=None, description="publisher | repository.")


class OpenAccessResult(BaseModel):
    """Where a paper may be read, and on what terms. Free to read is not free to reuse."""

    doi: str | None = Field(default=None, description="The DOI asked about.")
    is_open_access: bool | None = Field(default=None, description="null means unchecked.")
    best_location: OpenAccessLocation | None = Field(
        default=None, description="The host's own pick."
    )
    locations: list[OpenAccessLocation] = Field(default_factory=list, description="All of them.")
    sources: list[SourceStatus] = Field(default_factory=list, description="Who answered.")
    findings: list[LintFinding] = Field(default_factory=list, description="Notes and warnings.")


class SupplementaryFileInfo(BaseModel):
    """One supplementary object as the publisher posted it."""

    name: str = Field(description="Filename as published, e.g. `41467_2018_3242_MOESM5_ESM.xlsx`.")
    url: str | None = Field(
        description=(
            "Where it downloads from, checked before it was listed; pass it to "
            "`fetch_supplementary`. **null means the file exists and no host we can reach "
            "serves it**, not that it is missing. `notes` says so."
        )
    )
    extension: str = Field(description="Lowercased, from the name. Never inferred from content.")
    caption: str | None = Field(
        default=None,
        description=(
            "The publisher's own caption, unimproved. Often uninformative — *Additional file 3.* "
            "is a real one — so treat a blank-looking caption as the publisher's silence rather "
            "than as a description of the file."
        ),
    )
    size_bytes: int | None = Field(
        default=None, description="From `content-length` when the host sent one; null otherwise."
    )


class SupplementaryList(BaseModel):
    """What a paper published alongside itself, and how we found out.

    Three-valued on purpose: `none_published` and `not_determinable` are different
    answers and collapsing them is how a gap in our coverage gets recorded as a fact
    about the paper.
    """

    doi: str | None = Field(default=None, description="The DOI the ladder ran against.")
    pmcid: str | None = Field(default=None, description="The PMC id, when the article is in PMC.")
    verdict: str = Field(
        description=(
            "`found` | `none_published` | `not_determinable`. **`not_determinable` is not "
            "`none_published`**: it means no rung could answer — we hold no URL pattern for "
            "this publisher, or no file answered under the names we guess — and it "
            "is never evidence the article has no supplementary material."
        )
    )
    rung: str = Field(
        description=(
            "`europepmc_xml` | `publisher_pattern` | `none`. The XML rung gives real names and "
            "extensions; the pattern rung guesses extensions and stops enumerating on a guess. "
            "`publisher_pattern` after an XML that listed files no host serves (an NIH author "
            "manuscript's `NIHMS…` deposit) names those files in `notes`, not in `files`."
        )
    )
    publisher: str | None = Field(default=None, description="The family the DOI prefix names.")
    files: list[SupplementaryFileInfo] = Field(default_factory=list)
    why_not: str | None = Field(
        default=None, description="Set when `verdict` is `not_determinable`: what stopped it."
    )
    notes: list[str] = Field(
        default_factory=list, description="What this answer is bounded by. Read before trusting it."
    )


class SupplementaryFetch(BaseModel):
    """One supplementary file on disk. Nothing is parsed for you."""

    url: str = Field(description="What was fetched.")
    path: str | None = Field(
        default=None, description="Local path under the resolved cache dir, or null on failure."
    )
    retrieved: bool = Field(description="Whether bytes came back.")
    size_bytes: int | None = Field(default=None, description="Bytes written.")
    content_type: str | None = Field(default=None, description="As the host reported it.")
    note: str | None = Field(default=None, description="Why not, when `retrieved` is false.")


class SupplementaryDescription(BaseModel):
    """The shape of a workbook: which sheets, and what they call themselves.

    Inventory, never rows. Which sheet supports a given row's claim is a judgement
    about that row, so this reports what is there and stops.
    """

    path: str = Field(description="The file described.")
    is_workbook: bool = Field(description="False for a PDF, a CSV or anything not an xlsx zip.")
    sheets: list[str] = Field(
        default_factory=list,
        description="Sheet names in book order — commonly `ST1`…`ST14`, plus a contents sheet.",
    )
    table_titles: list[str] = Field(
        default_factory=list,
        description=(
            "Cell strings that open with a supplementary label and its number (*Supplementary "
            "Table S8: …*, *SUPPLEMENTARY DATA 2: …*, *Additional file 3 …*, *Table S1 …*), "
            "whole across rich-text runs, sorted by number; one over 300 characters is cut and "
            "ends ` …`. A contents sheet and the sheet itself may each title a table. A sheet "
            "named `ST8` and a title reading `Supplementary Table S8: …` are the two halves of "
            "the same map, and neither alone tells you which sheet answers your question."
        ),
    )
    note: str | None = Field(default=None)


class AlleleIdentity(BaseModel):
    """One expression's outcome at the allele registry. Read `outcome`, not the count."""

    expression: str = Field(description="The HGVS expression asked, exactly as sent.")
    outcome: str = Field(
        description=(
            "`registered` — the registry holds this allele and names it. `unregistered` — "
            "well-formed and not held, which is NOT 'does not exist': 9 of 20 identities in "
            "the survey behind this tool carried no external cross-reference at all. "
            "`reference_mismatch` — the base asserted as reference is not the one at that "
            "position, which is evidence about direction rather than a failed request. "
            "`malformed` — the expression could not be read, so no allele was asked about and "
            "no negative may be recorded. `unavailable` — the service did not answer."
        )
    )
    caid: str | None = Field(
        default=None, description="The canonical allele identifier, when one was named."
    )
    title: str | None = Field(
        default=None,
        description=(
            "The registry's own title, which it writes in the newest transcript version it "
            "knows. A title reading `.4:c.198_221del` for a `.3:c.197_220del` you sent is the "
            "3' rule renormalizing inside a repeat plus that retitling — two behaviours that "
            "read as one version-shift story. It is not evidence your numbering is off by one."
        ),
    )
    external_records: list[str] = Field(
        default_factory=list,
        description="Which external databases carry it. Absence is not evidence against.",
    )
    rsids: list[str] = Field(
        default_factory=list,
        description=(
            "The dbSNP rsIDs the registry links to this allele. Ask `lookup_variant(rsid=...)` "
            "for its loci and ClinVar calls. Empty means the registry links none, not that "
            "dbSNP lacks it. An rsID names a position, so its other alleles share it."
        ),
    )
    detail: str | None = Field(default=None, description="What the outcome means for this row.")


class AlleleIdentityReport(BaseModel):
    """Every expression asked, and what having more than one identifier means.

    Asks; it does not decide. Constructing the expressions, and choosing between
    two that both register, are judgements about the row being authored.
    """

    answers: list[AlleleIdentity] = Field(description="One per expression, in the order asked.")
    distinct_ids: list[str] = Field(
        default_factory=list, description="Distinct canonical identifiers across the answers."
    )
    collapsed: bool = Field(
        description=(
            "True when every registered expression named ONE allele — different spellings of "
            "the same thing, so there was never a choice to make. This is the step that "
            "dissolves most apparent ambiguity for free."
        )
    )
    note: str | None = Field(
        default=None, description="Present when the answers name different alleles."
    )


class SupplementaryRows(BaseModel):
    """One sheet's cells. The last rung of the ladder, and it stops at the cells.

    `describe_supplementary` says which sheets exist; this returns the rows of one
    you named. It does not pick the sheet, find the header or select the rows that
    answer a claim — those are judgements about the row being authored, and the
    reason `fetch_fulltext` returns no best-matching passage either.
    """

    path: str = Field(description="The workbook read.")
    sheet: str = Field(description="The sheet read, exactly as it is named in the book.")
    sheets_available: list[str] = Field(
        default_factory=list, description="Every sheet in the book, in book order."
    )
    rows: list[list[str | int | float | bool | None]] = Field(
        default_factory=list,
        description=(
            "The window, one list per row, every row padded to `width` so a caller may zip "
            "against a header without columns shifting. Rows come back as the sheet has them "
            "— a title row, a blank, a two-level header and the data are all here, in order, "
            "because which row is the header is read off them rather than guessed for you."
        ),
    )
    offset: int = Field(description="0-based index of the first row returned.")
    width: int = Field(description="Columns, taken over populated rows.")
    total_rows: int = Field(
        description="Rows the sheet spans, INCLUDING trailing blank ones a producer left."
    )
    last_populated_row: int | None = Field(
        default=None,
        description=(
            "0-based index of the last row with anything in it — page on THIS, not on "
            "`total_rows`. Measured on one real workbook: 1000 spanned, 265 populated. "
            "`null` means the sheet is empty, which is a fact about the sheet."
        ),
    )
    truncated: bool = Field(
        description="Whether populated rows remain past this window. Ask again with a higher "
        "`offset`; nothing here is a summary of what was left out."
    )
    saved_path: str | None = Field(
        default=None,
        description=(
            "Set only when `save_from_row` was given: the CSV written from that header row "
            "to `saved_last_row`, in the supplementary cache, never in a spec directory. "
            "Pass it as `draft_from_supplement`'s `file`."
        ),
    )
    saved_last_row: int | None = Field(
        default=None, description="0-based index of the last sheet row the CSV covers."
    )
    saved_data_rows: int | None = Field(
        default=None,
        description="Rows written under the header. Fully blank rows are not written; "
        "`saved_blank_rows_skipped` counts them.",
    )
    saved_blank_rows_skipped: int | None = Field(default=None)
    saved_renamed_headers: list[str] = Field(
        default_factory=list,
        description=(
            "A header name the sheet repeats is numbered from its second use (`P`, `P #2`), "
            "because the drafter binds a column by name and refuses one that matches twice. "
            "One line per renamed column; bind the one you mean by its saved name."
        ),
    )
    saved_blank_headers: list[str] = Field(
        default_factory=list,
        description=(
            "Columns saved with no name that hold a value in a written row, by 0-based "
            "position: nothing can bind them. A header deeper than one row is the usual cause; "
            "save again with `save_header_rows`."
        ),
    )
    saved_filtered_out: int | None = Field(
        default=None,
        description="Rows left out by `save_keep_column`/`save_keep_values`; null when no "
        "filter was asked. `saved_data_rows` counts the rows kept.",
    )
    saved_estimate_columns: list[str] = Field(
        default_factory=list,
        description="The estimate, lower and upper columns `save_estimate_column` added, as "
        "saved. Bind the estimate one as the drafter's coefficient.",
    )
    saved_estimates_split: int | None = Field(
        default=None, description="Cells read as an estimate with its interval."
    )
    saved_estimates_plain: int | None = Field(
        default=None, description="Cells holding a bare number: estimate only, no interval."
    )
    saved_estimates_empty: int | None = Field(default=None)
    saved_estimates_unread: int | None = Field(
        default=None,
        description="Non-empty cells in neither shape, left blank in the new columns, so the "
        "drafter refuses those rows rather than reading a number out of them.",
    )
    saved_unread_examples: list[str] = Field(
        default_factory=list, description="Up to five of those cells, as the sheet has them."
    )


class FullTextResult(BaseModel):
    """A document to read. Never a passage, and never a suggested quote."""

    pmid: str | None = Field(default=None, description="The PMID, when known.")
    pmcid: str | None = Field(default=None, description="The PMC id used to retrieve.")
    doi: str | None = Field(default=None, description="The DOI, when known.")
    retrieved: bool = Field(description="Whether any text came back.")
    text: str | None = Field(default=None, description="The document, whitespace-normalized.")
    text_source: str | None = Field(
        default=None,
        description=(
            "`fulltext` (Europe PMC) | `pmc_bioc` (PMC's BioC copy, tables as tab-separated "
            "rows) | `abstract` | null. **null means nothing was retrieved**, not that the "
            "paper has no text — and an abstract is named as the substitute rather than passed "
            "off as the article."
        ),
    )
    truncated: bool = Field(default=False, description="Whether `max_chars` cut the text.")
    locations: list[OpenAccessLocation] = Field(
        default_factory=list, description="Where to read it, when the text could not be fetched."
    )
    findings: list[LintFinding] = Field(
        default_factory=list,
        description=(
            "Includes the standing note that no passage was extracted for you, and what that "
            "costs: once you read a fulltext here, `quotes_found` on that row stops being "
            "independent evidence and becomes a citation-pairing check."
        ),
    )


class CitationGraph(BaseModel):
    """Papers citing this one, or cited by it — the 'has it been replicated' question."""

    paper_id: str = Field(description="What was asked about.")
    direction: str = Field(description="citing | cited_by.")
    total: int | None = Field(
        default=None,
        description="How many works the whole list holds at Semantic Scholar: **the number to "
        "judge replication by**, not the length of `papers`. Null when it could not be asked, "
        "often a rate limit: `citation_count` from `literature_search` then answers.",
    )
    truncated: bool | None = Field(
        default=None,
        description="True when `papers` stops at `limit` and more exist; null when nothing "
        "answered.",
    )
    papers: list[LiteratureCandidate] = Field(description="At most `limit` of them.")
    sources: list[SourceStatus] = Field(default_factory=list, description="Who answered.")
    withheld: list[LintAlteration] = Field(default_factory=list, description="DOIs, with refusals.")


# --------------------------------------------------------------------------- #
# Enrichment
# --------------------------------------------------------------------------- #
class CatalogScoreAnswer(BaseModel):
    """One bound PGS Catalog score, as 0.12's `enrich` answered it (RM542 C2, `ScoreReport`)."""

    outcome: str = Field(
        description="Upstream's word. `verified`: the terms this run read (fetched, or the stored "
        "catalog_score_terms.csv when its rows are on the module's build) hash to pgs.csv's "
        "`scoring_digest`: unchanged since pinned, not shown right. `mismatch`: they hash to "
        "something else. `unverifiable`: not checked (offline, no stated digest, or the Catalog "
        "could not answer; `reason` says which), never a pass. Review the terms before pinning "
        "their `digest`."
    )
    reason: str = Field(description="Why, in upstream's words; empty for a plain `verified`.")
    digest: str | None = Field(
        default=None, description="The digest of the terms this run read; null when none was read."
    )
    position_disagreements: int | None = Field(
        default=None,
        description="Rows the Catalog marks `hm_match_pos=False`; null when not counted.",
    )
    missing_other_alleles: int | None = Field(
        default=None, description="Rows without `other_allele`; null when not counted."
    )
    weight_type: str | None = Field(
        default=None, description="The file's single `weight_type`; null when mixed or absent."
    )
    source: str | None = Field(
        default=None,
        description="Where this run read the terms (0.14, upstream's `SCORE_SOURCES`: "
        "`ebi_rest`, `just_prs_mirror`, `pgs_file`, `local_cache`, `stored_table`); null when "
        "none was read.",
    )
    source_release: str | None = Field(
        default=None,
        description="That source's release, as it states it. Read it beside `source` only: "
        "a date alone does not say whose copy it dates.",
    )


class SpeciesDeclined(BaseModel):
    """The sources a run declined for the module's stated species (enricher RM667), by name."""

    pass_name: str = Field(description="The upstream pass that declined (`enrich`).")
    source: str = Field(description="The sources it did not ask, upstream's own wording.")
    species: int = Field(description="The NCBI taxon the module states.")


class SpeciesLinkAnswer(BaseModel):
    """What a run did with an animal module's Ensembl species (enricher RM683)."""

    species: str = Field(description="Ensembl's name for the species.")
    genome_build: str = Field(description="The assembly the module states.")
    served: str | None = Field(
        default=None,
        description="The assembly Ensembl answered it serves; null when it was not asked.",
    )
    outcome: str = Field(
        description="Upstream's `SPECIES_LINK_OUTCOMES` member: `asked` (rsIDs placed on the "
        "assembly Ensembl serves), `other_build` (Ensembl serves another assembly, declined by "
        "name), `not_asked` or `unreachable` (nothing placed, nothing checked)."
    )


class SpellableDeletionRow(BaseModel):
    """One symbolic deletion and the alleles the reference spells it as at its stated anchor."""

    chrom: str
    start: int = Field(description="1-based VCF anchor, as authored.")
    token: str = Field(description="The symbolic allele as authored, e.g. `<DEL:3>`.")
    ref: str = Field(description="The spelled reference allele.")
    alt: str = Field(description="The spelled alternate allele.")


class EnrichReport(BaseModel):
    """Outcome of a resolution pass. Writes ``resolution.csv`` unless dry."""

    success: bool = Field(description="Whether the pass completed.")
    spec_dir: str = Field(description="The spec directory.")
    mode: str = Field(description="strict | best_effort.")
    offline: bool = Field(description="Whether this ran cache-only.")
    checks_scoped_to_written: bool = Field(
        default=False,
        description="True when `verify_written_only` scoped the row checks to the rows this "
        "run wrote: rows already recorded were not checked again, which is not a pass.",
    )
    resolved: int = Field(
        description="Loci that reached a coordinate — `status: resolved` rows only. It is "
        "NOT the row count of resolution.csv: a `not_found` or `ambiguous` row is written "
        "too, and is also listed in `unresolved`. Read the two together; they no longer "
        "sum past the subject count."
    )
    subjects: int | None = Field(
        default=None,
        description="Distinct variant keys this run considered, those already placed included "
        "(upstream's `EnrichmentResult.subjects`, 0.15), counted even when a species decline "
        "resolves none. `0` is an answer (nothing to resolve, and `fully_resolved` is then "
        "vacuous); **null is not 0**: nothing counted them.",
    )
    unresolved: list[str] = Field(description="Variant keys that reached no coordinate.")
    withheld_rsids: dict[str, list[str]] | None = Field(
        default=None,
        description="Enricher RM731, an animal module's rsIDs that got no new row, by reason: "
        "`ref_mismatch` means the reference base Ensembl maps disagrees with the assembly, "
        "`ref_unreadable` only that the base could not be read, so a re-run may place it. "
        "Empty: none withheld. Null: not reported (the run failed).",
    )
    partially_withheld_rsids: dict[str, list[str]] | None = Field(
        default=None,
        description="The same reasons for rsIDs where another placement did produce a row, so "
        "they are NOT in `unresolved`: read this even when `fully_resolved` is true.",
    )
    sources: list[str] = Field(description="Which tiers contributed.")
    ref_mismatches: list[str] = Field(
        description="THE check nothing offline can catch. A 'coordinate shifted 1 base' "
        "line is about `start`, not `ref`: `start` is the 1-based VCF position. "
        "Empty with `ref_not_checked` set means UNCHECKED, not clean."
    )
    ref_checked: int | None = Field(
        default=None,
        description="Rows whose authored ref was read and compared: the denominator of "
        "`ref_mismatches`. None when the result does not say.",
    )
    ref_not_checked: str | None = Field(
        default=None,
        description="Why the reference-allele check did not run, when it did not "
        "(upstream's reason: `offline` with no FASTA, `unreachable` when every "
        "read failed). Offline with a host FASTA (`sequence_uri`) the check runs.",
    )
    clin_sig_conflicts: list[str] = Field(description="Authored clin_sig vs ClinVar. Never fatal.")
    clin_sig_not_checked: str | None = Field(
        default=None, description="Why the clin_sig check did not run, when it did not."
    )
    clin_sig_compared: int | None = Field(
        default=None,
        description="Authored clin_sig values the ClinVar snapshot could answer, upstream's "
        "denominator for `clin_sig_conflicts`. Null when no comparison ran.",
    )
    clin_sig_no_record: int | None = Field(
        default=None,
        description="Resolved rows ClinVar held nothing for at those coordinates, so their "
        "clin_sig was not compared: unchecked, not agreed (a right-shifted indel spelling is "
        "one way in). Null when no comparison ran.",
    )
    clin_sig_not_asked: list[str] | None = Field(
        default=None,
        description="Authored clin_sig values the comparison withheld, never asked, as "
        "`key (reason)`: a right-shifted indel whose leftmost spelling this run could not read "
        "(enricher 0.12, C1). Counted in neither `clin_sig_compared` nor `clin_sig_no_record`: "
        "unchecked, not agreed. Empty means none; null means no comparison ran.",
    )
    stale_rsids: list[str] = Field(
        description="rsIDs the identifier check found merged or withdrawn. That check asks a "
        "live source, so an offline run leaves this empty: there the dbSNP history lane's "
        "verdicts are in resolution.csv's rsid_status, and a withdrawn rsID is named in "
        "`warnings`."
    )
    allele_mismatches: list[str] = Field(
        default_factory=list,
        description="rsIDs the source HAS, answered only at loci the authored genotype "
        "cannot host, so no resolution.csv row was written and the key is in `unresolved`. "
        "Not an rsID the source lacks: what did not match is the alleles. Each names the "
        "authored genotype and every locus offered; `fits the other strand` marks a likely "
        "strand flip, the usual cause.",
    )
    vrs_minted: int | None = Field(default=None, description="VRS allele ids stamped.")
    different_events: list[str] = Field(
        default_factory=list,
        description="Rows this pass wrote to resolution.csv with `authored_event: "
        "different_event`: the rsID resolved somewhere the authored coordinate is not, so "
        "the row names two variants. Each line gives the key, where the rsID landed and the "
        "authored coordinate judged. Not an Ensembl outage and not a strand question: one of "
        "the two identity cells is wrong, and which is the author's call. The compile warns "
        "on these and still succeeds under strict.",
    )
    par_twins_dropped: list[str] = Field(
        default_factory=list,
        description="Pseudoautosomal loci left out, as `rsID chrom:start` of each Y twin: "
        "dbSNP places the rsID on X and on Y in PAR1/PAR2, one place spelled twice, and only "
        "the X spelling was recorded, since annotation sources use X and a standard GRCh38 "
        "analysis set hard-masks the Y PAR. Informational, not a finding. `keep_par_twin=true` "
        "records both.",
    )
    answer_usage: list[str] = Field(default_factory=list, description=ANSWER_USAGE)
    build_diagnoses: list[str] = Field(
        default_factory=list,
        description="Which `ref_mismatches` read as GRCh37 (hg19) coordinates in a GRCh38 "
        "module, one line per reason with a count and examples, upstream's own wording. Asked "
        "of the mismatched rows only, and of at most a bounded number of them.",
    )
    build_not_diagnosed: str | None = Field(
        default=None,
        description="Why `build_diagnoses` was not computed, or null when it was: "
        "`no_ref_mismatches` (nothing to ask) or `skipped_offline`. An empty list with this "
        "null means asked, and nothing pointed at another build.",
    )
    resolution_rows_dropped: list[str] | None = Field(
        default=None,
        description="resolution.csv rows there before this run and gone after it, each as "
        "`key (status, source=…)`: an ordinary enrich drops a recorded row for a variant no "
        "table names, but keeps a `source=manual` one (enricher RM569). A `source=manual` row "
        "gone anyway is printed whole in `warnings` so it can be put back. Empty means none "
        "went; null means not counted (the run failed, or the file could not be read).",
    )
    catalog_scores: dict[str, CatalogScoreAnswer] | None = Field(
        default=None,
        description="Each PGS Catalog score pgs.csv binds to a local model, by pgs_id, with "
        "what checking its scoring file found. Empty means none is bound; null means not "
        "reported (the run failed).",
    )
    declined: SpeciesDeclined | None = Field(
        default=None,
        description="Enricher RM667: the sources this run declined for the module's stated "
        "species. Read it before any empty list here: beside a decline, `[]` means not asked, "
        "never clean, positions excepted where `species_link` says `asked`. Null: nothing "
        "declined (a human module), or the run failed.",
    )
    species_link: SpeciesLinkAnswer | None = Field(
        default=None,
        description="Enricher RM683: what the run did with the module's Ensembl species in "
        "place of the declined human links. Null when none applies (a human module, a taxon "
        "Ensembl does not serve, no rsID to place) or the run failed.",
    )
    unplaced_mirrored: str | None = Field(
        default=None,
        description="Enricher RM673 (`unplaced_mirrored_genotype`): the compiler's finding "
        "that the proposed resolution.csv leaves a mirrored carrier genotype unplaced. Null "
        "when there is none, or the run failed.",
    )
    spellable_deletions: list[SpellableDeletionRow] | None = Field(
        default=None,
        description="Enricher RM656: every symbolic deletion the reference spells at its stated "
        "anchor, so check POS and use the spelled alleles. Partial when "
        "`spellable_deletions_not_checked` is set. Null: not reported (the run failed).",
    )
    spellable_deletions_not_checked: str | None = Field(
        default=None,
        description="Upstream's reason some candidate deletion could not be read (no reference "
        "to read, or a read failed); set, the list beside it is partial. Null beside a list: "
        "every candidate was read.",
    )
    warnings: list[str] = Field(default_factory=list, description="Advisory notes.")
    note: str = Field(description="What to do next, including how to regenerate.")


# --------------------------------------------------------------------------- #
# Registry
# --------------------------------------------------------------------------- #
class RegistryModule(BaseModel):
    """One module as the registry catalog sees it."""

    canonical_id: str = Field(description="namespace/name@version.")
    namespace: str = Field(description="Owning namespace.")
    name: str = Field(description="Module name.")
    version: str | None = Field(default=None, description="Latest version.")
    title: str | None = Field(default=None, description="Display title.")
    description: str | None = Field(default=None, description="One-line description.")
    short_description: str | None = Field(
        default=None,
        description="The subtitle `registry_set_subtitle` set, which the catalog's card shows "
        "in place of `description`; null when none is set.",
    )
    genes: list[str] = Field(
        default_factory=list,
        description="Genes covered — **a sample, not the set**. The catalog cuts this to the "
        "first few alphabetically, so a module naming 22 genes shows three and looks complete. "
        "Read `gene_count` beside it before filtering on this list; searching BY gene is "
        "unaffected and matches against all of them.",
    )
    gene_count: int | None = Field(
        default=None,
        description="How many genes the module covers, which is what tells you whether `genes` "
        "above is the whole list. **null is not 0** — it means the catalog did not report a "
        "count, not that the module covers no genes.",
    )
    variant_count: int | None = Field(default=None, description="Variants in the module.")
    license: str | None = Field(default=None, description="Declared licence.")
    genome_build: str | None = Field(
        default=None,
        description="The genome build the latest version states (`GRCh38` for a human "
        "module); a module for another species states its own. Null when the catalog "
        "did not say.",
    )
    species: int | None = Field(
        default=None,
        description="NCBI taxon id of the organism the module is about (9606 human, 9615 dog). "
        "**Null means it cannot be said**, so match it against no genome; read "
        "`species_source` beside it.",
    )
    species_name: str | None = Field(
        default=None, description="The author's label for the taxon, when stated."
    )
    species_source: str | None = Field(
        default=None,
        description="Where the taxon comes from, in the catalog's words: `stated`, "
        "`pre_0_14_default` (compiled before 0.14, so human), `genome_build` (read off a known "
        "build) or `unknown`. Null when the catalog sent no species block (a server before 0.44).",
    )
    facts: dict[str, bool] | None = Field(
        default=None,
        description="Which fact tables the latest version carries, by the catalog's own keys. "
        "`ancestry_panel` true is a reference panel, whose `variant_count` is 0 and which says "
        "nothing about a person. A key that is missing was not said, never false.",
    )


class RegistrySearchResult(BaseModel):
    """A page of registry search results."""

    total: int = Field(description="Total matches.")
    page: int = Field(description="1-based page number.")
    modules: list[RegistryModule] = Field(description="This page of results.")
    target: str | None = Field(
        default=None,
        description=(
            "Which instance answered: 'prod' (the published catalog) or 'test' (the polygon, "
            "where a publish is a rehearsal and can be deleted again). Kept on the result "
            "because nothing in a registry payload says which one it came from."
        ),
    )
    registry_url: str = Field(description="Which registry answered.")
    next_step: str = Field(
        default="",
        description=(
            "What this page does and does not establish — **read it before believing a "
            "`total` of 0.** An unfiltered listing leaves the instance's test/sandbox "
            "namespaces out, so a zero can be the filter rather than the catalog."
        ),
    )


class PublishedClaims(BaseModel):
    """What published modules say about one variant or one gene (registry 0.31)."""

    target: str = Field(description="Which instance answered: 'prod' or 'test'.")
    registry_url: str = Field(description="Which registry answered.")
    asked: str = Field(description="'variant' or 'gene': which question this answers.")
    key: str = Field(description="The spelling or symbol asked, as sent.")
    variant_keys: list[str] = Field(
        default_factory=list,
        description="Every key the spelling resolved to (variant only). The spelling asked is "
        "always among them; a second key means a stored alias matched it.",
    )
    spellings: list[str] = Field(
        default_factory=list,
        description="The key as asked, then the stored forms the registry folded it onto "
        "(variant only, registry 0.32). Empty from an older instance.",
    )
    matched: bool | None = Field(
        default=None,
        description="Whether any of `spellings` is stored for a visible module (variant only, "
        "registry 0.32): false with no claims is a variant no module spells, true with no claims "
        "is one modules name without a claim. Null when the instance did not say.",
    )
    modules: list[str] = Field(
        description="Every module with a claim here, whole even when `claims` is cut."
    )
    claims_by_module: dict[str, int] = Field(
        description="Claims per module, counted over all of them."
    )
    claims_total: int = Field(description="How many claims the registry returned.")
    claims: list[dict[str, Any]] = Field(
        description="The claim rows as the registry sends them (columns by presence), sorted by "
        "module, variant, kind and genotype; at most `limit` of them."
    )
    truncated: bool = Field(description="True when `claims` holds fewer than `claims_total`.")
    variants: int | None = Field(
        default=None, description="Distinct variants under the gene (gene only)."
    )
    conflicts: dict[str, Any] | None = Field(
        default=None,
        description="The registry's disagreement marker, verbatim (variant only): `pairs` of "
        "modules giving one allele opposite directions for one genotype and trait, `compared`, "
        "and `incomparable` by reason. A fact about two statements, never a verdict on either.",
    )
    not_projected: int = Field(
        description="Visible modules with no projection yet: their absence here is not agreement."
    )
    message: str = Field(description="What this answer does and does not establish.")


class PublishedVersion(BaseModel):
    """One published version built from the same authored data."""

    canonical_id: str = Field(description="namespace/name@version.")
    namespace: str = Field(description="Namespace.")
    name: str = Field(description="Module name.")
    version: str = Field(description="Version.")
    yanked: bool = Field(description="Whether it has been yanked. A yank does NOT free the data.")


class DuplicateCheck(BaseModel):
    """Whether this spec's authored data is already published, under any name."""

    content_signature: str = Field(
        description=(
            "The signature of the authored rows — computed locally, no upload. This names the "
            "*data*, not a compiled artifact, so it catches a rename or a rebrand that a digest "
            "would miss."
        )
    )
    published_as: list[PublishedVersion] = Field(
        default_factory=list,
        description=(
            "Every version already built from identical data, earlier versions of the same module "
            "included. A hit under **another** module is what a publish refuses with `409 "
            "duplicate_content`; on production that is permanent, since a yank does not release "
            "the claim. A later version of the module that holds the rows is allowed."
        ),
    )
    free_to_publish: bool | None = Field(
        description=(
            "True when no other module holds the rows; false when one does, on production. "
            "**null when this call cannot say**: something matched and no `namespace`/`name` was "
            "given, or the match is on the polygon, which refuses only your own account's. A "
            "*duplicate* verdict only, never that the spec is valid or publishable."
        )
    )
    target: str = Field(description="Which instance answered: 'prod' or 'test' (the polygon).")
    registry_url: str = Field(description="Which registry answered.")


class ListingGroupRow(BaseModel):
    """One listing group (tab) a registry instance defines, in its own words."""

    key: str = Field(description="What `registry_search`'s `group` takes.")
    label: str | None = Field(default=None, description="Its display name.")
    description: str | None = Field(default=None, description="What it selects.")


class InstanceHealth(BaseModel):
    """What one registry instance says about itself."""

    reachable: bool = Field(description="Whether it answered at all.")
    target: str = Field(description="The target you asked for: 'prod' or 'test'.")
    registry_url: str = Field(description="The URL that was called.")
    status: str | None = Field(default=None, description="Its own status string, e.g. 'ok'.")
    version: str | None = Field(default=None, description="The registry version it runs.")
    mode: str | None = Field(
        default=None,
        description=(
            "The deployment's own answer to 'am I production or the polygon?' — 'prod' | 'test'. "
            "**null means it did not say**, which is not a pass: an instance too old to report "
            "its mode cannot have the target verified against it, and every write tool refuses "
            "rather than guessing."
        ),
    )
    mode_matches_target: bool | None = Field(
        default=None,
        description=(
            "Whether the instance's own mode agrees with the target you named. null when it "
            "reported no mode — never False, because unreported is not disagreement."
        ),
    )
    catalog: dict = Field(default_factory=dict, description="Its module/version counts, if given.")
    server_format: str | None = Field(
        default=None,
        description=(
            "The `just-dna-format` contract this deployment serves. **This, not `version`, is "
            "what decides whether you can publish to it**: an instance can be up, healthy and "
            "the right mode while refusing every write, because compiled artifacts do not "
            "interoperate across a 0.x minor. null means it is too old to report one."
        ),
    )
    client_format: str | None = Field(
        default=None,
        description="The `just-dna-format` this server is running, for the comparison beside it.",
    )
    contract_compatible: bool | None = Field(
        default=None,
        description=(
            "Whether the two formats interoperate. **False means every publish, validate, check, "
            "download and import refuses with a 409 while the cheap reads keep working** — so a "
            "green `status` above is not the answer to 'can I work with this instance'. null "
            "means the deployment did not report a version, which is not a pass."
        ),
    )
    contract_note: str | None = Field(
        default=None,
        description="Upstream's own sentence about the mismatch, verbatim, when there is one.",
    )
    groups: list[ListingGroupRow] | None = Field(
        default=None,
        description=(
            "The listing groups this instance defines (`GET /modules/groups`), the values "
            "`registry_search`'s `group` takes. null when they could not be read, which is "
            "not 'no groups'."
        ),
    )
    message: str = Field(description="What this means, in one line.")


class PublishPreflight(BaseModel):
    """A server-side dry run: would this spec publish, and what stops it.

    Two verdicts, deliberately separate, and **neither is named "will publish"**.
    ``module_level_clear`` covers the gates that do not scale with variant count;
    ``verdict`` is the whole dry run including the network tier, and is null when
    that tier did not run.
    """

    spec_dir: str = Field(description="The spec directory that was sent.")
    namespace: str = Field(description="Namespace it was checked against.")
    name: str = Field(description="Module name it was checked against.")
    strict: bool = Field(description="The mode the findings were graded under.")

    valid: bool | None = Field(
        default=None,
        description=(
            "Whether the spec validates under `strict`. **null means it was never "
            "validated** — no token, so the spec was never uploaded and nothing ran. null is "
            "not a failure and not a pass: `validate_module(strict=true)` answers the same "
            "question locally and needs no credential."
        ),
    )
    errors: list[str] = Field(default_factory=list, description="Blocking findings.")
    errors_summary: dict[str, int] | None = Field(
        default=None,
        description="`errors` counted by the registry's refusal code (registry 0.44, format "
        "RM378), so branch on a code, never a phrase; a code you do not know is an error of a "
        "kind you cannot name. Null means not reported (an older registry).",
    )
    warnings: list[str] = Field(default_factory=list, description="Non-blocking findings.")
    info: list[str] = Field(
        default_factory=list,
        description="Accepted but noteworthy — keys the server dropped, a version it coerced.",
    )

    module_level_clear: bool | None = Field(
        default=None,
        description=(
            "**Read this as 'nothing module-level blocks this', never as 'this will publish'.** "
            "It composes exactly three gates: the spec validates under strict, `module.name` "
            "matches the path, and no other module already holds identical data. It says "
            "nothing about the network tier, so a clear answer here is not a green light. "
            "**null when the gates did not run** — with no token none of the three is asked, "
            "and `false` there would assert that something module-level blocks a publish, "
            "which is as unestablished as the clear answer would be."
        ),
    )
    name_matches_path: bool | None = Field(
        default=None,
        description=(
            "Whether the spec's `module.name` matches `name`. A publish 422s if not. **null "
            "means the comparison never ran** — the two may match perfectly."
        ),
    )
    published_as: list[PublishedVersion] = Field(
        default_factory=list,
        description=(
            "Every version already built from identical data, this module's own included. Not a "
            "refusal by itself: `published_elsewhere` is."
        ),
    )
    published_elsewhere: list[PublishedVersion] = Field(
        default_factory=list,
        description="Those under another module: what a publish refuses as `duplicate_content`.",
    )
    content_signature: str | None = Field(
        default=None,
        description="Content identity of the authored rows; null when a data CSV will not parse.",
    )

    verdict: bool | None = Field(
        default=None,
        description=(
            "The full dry run's answer, including the network tier. **null means the dry run did "
            "not reach a verdict** — the enrichment tier was skipped (see `verdict_unavailable`) "
            "— and null is never a pass. Only `registry_check` sets this; `registry_validate` "
            "leaves it null because it never runs that tier at all."
        ),
    )
    verdict_unavailable: str | None = Field(
        default=None,
        description=(
            "Why `verdict` is null. e.g. `invalid_spec` — nothing to enrich yet, so the errors "
            "above are already the answer."
        ),
    )
    rerun_rather_than_fix: list[str] = Field(
        default_factory=list,
        description=(
            "rsIDs whose failure a re-run may clear: live Ensembl could not be *asked* about "
            "them (offline: the registry's snapshot could not place them, so only a re-run "
            "with `offline=false` asks), or answered an indel whose anchor base could not be "
            "read. **A false "
            "`verdict` alongside these means 're-run', not 'go fix your spec'**, unless "
            "`next_step` says other blockers stand too: a strict publish against an unreachable "
            "Ensembl really does refuse, but the variant may be perfectly findable."
        ),
    )
    unresolved_causes: dict[str, list[str]] = Field(
        default_factory=dict,
        description=(
            "Why positions did not resolve, where the registry said: cause -> rsIDs or loci. "
            "`unreachable` and `unanchored` are transient (re-run); the rest are answers a re-run "
            "repeats, each remedy in its `unresolved:` line."
        ),
    )
    passes: dict[str, str] = Field(
        default_factory=dict,
        description=(
            "Each optional pass of `registry_check` -> what became of it: `ran`; `partial` (some "
            "of it compared, the rest is in `unchecked`); `not_requested`; `no_answer` (asked for, "
            "nothing came back, e.g. on an invalid spec); `skipped_offline`; `skipped` (its "
            "sources need a `declared_use` or a snapshot); `unreachable`; `retired`; "
            "`could_not_run`. Only `ran` makes silence about a pass mean it found nothing. Empty "
            "on `registry_validate`, which runs none."
        ),
    )
    unchecked: list[str] = Field(
        default_factory=list,
        description=(
            "Checks that did not run, each with the reason. A check the operator disabled or has "
            "no snapshot for is not a defect in your module and never blocks a publish — but it "
            "is not a passed check either, which is why it is listed rather than dropped."
        ),
    )
    blocking: list[str] = Field(
        default_factory=list,
        description="What actually stands between this spec and a publish, in one list.",
    )
    non_blocking: list[str] = Field(
        default_factory=list,
        description=(
            "Findings worth reading that do NOT move the verdict. An optional pass's line opens "
            "with the pass's name and never predicts a refusal. The line about repeated quotes is "
            "this layer's own, read from your `studies.csv`."
        ),
    )
    stats: dict = Field(default_factory=dict, description="What the server counted in the spec.")
    elapsed_seconds: float | None = Field(
        default=None, description="How long the dry run took server-side."
    )
    target: str = Field(description="Which instance was aimed at: 'prod' or 'test' (the polygon).")
    registry_url: str | None = Field(
        default=None,
        description=(
            "Which registry answered. **null means none did** — the request never left, so "
            "naming a URL here would claim a round trip that did not happen."
        ),
    )
    next_step: str = Field(description="What to do with this result.")


# --------------------------------------------------------------------------- #
# Drafting and the fact passes
# --------------------------------------------------------------------------- #
class DraftedTable(BaseModel):
    """What a drafter did to one CSV. The four statuses are load-bearing."""

    csv: str = Field(description="The table kind written.")
    added: int = Field(description="Rows newly written.")
    already_present: int = Field(
        description="Keys a row the spec already held took; a repeat is dropped unread and may "
        "differ (module-draft)."
    )
    repeated_in_batch: int = Field(
        default=0,
        description="Rows this same draft repeated under a key it had just written (format "
        "0.13, RM562), dropped unread like `already_present`, which counted them until 0.13.",
    )
    differs: int = Field(
        description=(
            "Rows where the source DISAGREES with what you authored — **left unchanged and "
            "reported**. A disagreement is not a defect report: archives lag the edge, so your "
            "row may be right and current while the source is stale. Conforming it would destroy "
            "the evidence that the two disagree AND could silently degrade the module, with the "
            "check then agreeing with itself. Editing against a source needs a reason that "
            "outranks the source."
        )
    )
    invalid: int = Field(description="Rows the source proposed that failed validation.")
    differences: list[str] = Field(
        default_factory=list, description="Column-level detail for the `differs` rows."
    )
    shifted: int = Field(
        default=0,
        description=(
            "Existing rows whose line NUMBER moved because a new row landed in their group. "
            "Their cells are byte-identical — this explains a digest change that is not a "
            "content change."
        ),
    )
    written: bool = Field(description="False on a dry run.")


class DroppedPosition(BaseModel):
    """One star-allele defining position CPIC lists that the draft wrote no row of any kind for."""

    gene: str
    haplotype: str = Field(description="The haplotype, as the drafter names it (`*2`).")
    rsid: str | None = None
    chrom: str | None = None
    start: int | None = Field(default=None, description="GRCh38, 1-based, as CPIC gives it.")
    cpic_allele: str | None = Field(
        default=None,
        description="The value CPIC gives at the position, verbatim (`R` is A or G).",
    )
    reason: str | None = Field(
        default=None,
        description="Upstream's `unusable_allele_reason` for the value: `ambiguity`, `notation` "
        "(a deletion, insertion or repeat the drafter could not spell this run), `symbolic`, "
        "`unobservable`, `missing`; null when it names none.",
    )


class DraftResult(_NamesUpstreamCommands):
    """Outcome of drafting from a published source."""

    spec_dir: str = Field(description="The spec directory.")
    source: str = Field(
        description="clinvar | cpic | clinpgx | civic | mitomap | pubmind | strchive | "
        "prs_supplement | gwas_catalog."
    )
    declared_use: str = Field(description="The licence position you declared.")
    skipped: bool = Field(
        description=(
            "**True means nothing was fetched, because your `use` does not satisfy the source's "
            "terms.** This is the gate working, not a failure — do NOT retry with a different "
            "`use` to make it pass. That would be asserting a licence position to get data."
        )
    )
    tables: list[DraftedTable] = Field(default_factory=list, description="Per-CSV outcome.")
    warnings: list[str] = Field(default_factory=list, description="Including the refusal reason.")
    dry_run: bool = Field(description="Whether this was a preview.")
    candidates: int | None = Field(
        default=None,
        description=(
            "Rows the source offered before any were withheld. **`null` means this source does not "
            "report a candidate count**, never zero — three of the drafters do not."
        ),
    )
    withheld: dict[str, int] = Field(
        default_factory=dict,
        description=(
            "Candidates the drafter did not write, by its OWN named reason. Read this beside "
            "`candidates`: a source that offered 400 rows and wrote 12 is not the same module as "
            "one that offered 12, and only this field tells them apart."
        ),
    )
    source_findings: list[str] = Field(
        default_factory=list,
        description=(
            "What this particular source reports that the others do not — CIViC's refuted-beside-"
            "accepted claims, MITOMAP's stale identities, STRchive's contested loci. Carried "
            "across rather than flattened into `warnings`, because these are findings about the "
            "DATA an author has to read, not messages about the run."
        ),
    )
    panel_provenance: dict[str, Any] | None = Field(
        default=None,
        description=(
            "ClinVar only: the merged `panel_provenance:` block (genes, significance, snapshot "
            "pin, `genes_unmatched`), as upstream's drafter returned it."
        ),
    )
    panel_provenance_status: str | None = Field(
        default=None,
        description=(
            "ClinVar only: `written` (into module_spec.yaml, read back, logged), `unchanged`, "
            "`withheld: <why>` (nothing written; an authored significance that differs from "
            "this run's is yours to settle), or `preview` on a dry run."
        ),
    )
    class_counts: dict[str, dict[str, int]] | None = Field(
        default=None,
        description="`draft_from_supplement` on a multinomial model (0.14, RM626): each "
        "non-reference class, then its terms' append statuses, its constant included. Null for "
        "an additive model and for every other drafter.",
    )
    packed_cells: int | None = Field(
        default=None,
        description="`draft_from_supplement` (0.14, RM620): cells in a `packed` field whose "
        "interval was read and dropped, keeping the estimate. Null for every other drafter.",
    )
    next_step: str = Field(description="What to do now.")


class CpicDraftResult(DraftResult):
    """`draft_from_cpic`'s outcome: a draft's, plus the defining positions it did not draft.

    A subclass so the field rides on one tool's listing, not on every drafter's (RM184).
    """

    dropped_positions: list[DroppedPosition] | None = Field(
        default=None,
        description=(
            "CPIC only (RM184): the defining positions of the alleles this module holds that "
            "no `haplotypes.csv` or `haplotype_open_positions.csv` row carries, each with the "
            "value CPIC gave (an open position the drafter wrote is drafted, RM669). The module "
            "keeps no other trace of them, and a matcher that reads an absent position as the "
            "reference base may read the opposite of CPIC's value. A real run logs each to "
            "`logs/authoring.log` once; a dry run logs nothing. `[]`: every position is "
            "drafted. **Null: not traced** (a refused or skipped draft, or upstream picked its "
            "own CPIC client)."
        ),
    )


class LiteratureReport(BaseModel):
    """Outcome of the literature pass — the `literature.csv` pin."""

    success: bool = Field(description="Whether the pass completed.")
    spec_dir: str = Field(description="The spec directory.")
    mode: str = Field(description="strict | best_effort.")
    rows: int = Field(description="Rows in literature.csv after the merge.")
    missing: list[str] = Field(
        default_factory=list, description="PMIDs that did not resolve. Do not ship these."
    )
    doi_conflicts: list[str] = Field(
        default_factory=list,
        description=(
            "Your authored DOI disagrees with the registry's for this PMID. Reported, never "
            "rewritten: one of the two citations is the wrong paper and only you know which."
        ),
    )
    quotes_authored: int = Field(default=0, description="provenance_quote cells you wrote.")
    quotes_found: int = Field(
        default=0,
        description="Of those, located in retrievable text. Read it against `quotes_checked`.",
    )
    quotes_checked: int = Field(
        default=0,
        description=(
            "Of `quotes_authored`, how many a retrieved text settled, found or missed: the "
            "denominator for `quotes_found`. The rest were never established either way."
        ),
    )
    quotes_unchecked: int = Field(
        default=0,
        description="**Not failures** — nothing retrievable to check them against.",
    )
    unread_supplements: dict[str, dict[str, list[str]]] = Field(
        default_factory=dict,
        description="0.14: supplementary files this run did not read, by citation, then "
        "upstream's reason (`size cap`, `unsupported type`, `could not fetch`, ...), then the "
        "file names (empty where even the names were not to be had). A quote not found on such "
        "an article is unchecked, never missing.",
    )
    titles_as_quotes: list[str] = Field(
        default_factory=list,
        description="PMIDs whose `provenance_quote` IS the article's own title. A title is always "
        "inside its own fulltext, so the quote check on such a row CANNOT fail: it counts toward "
        "`quotes_found`, the module reports full quote coverage, and nothing about any claim has "
        "been witnessed. Warning-only, and the verdict comes from the citation's metadata rather "
        "than from the string's shape — length cannot separate a 17-word title from a 17-word "
        "sentence. Replace each with a passage that states the finding.",
    )
    coverage: str = Field(default="", description="Upstream's own prose summary.")
    skipped_offline: bool = Field(
        default=False,
        description=(
            "True means the pass did NOTHING. There is no offline literature snapshot and there "
            "will not be one; any existing literature.csv remains the pin."
        ),
    )
    warnings: list[str] = Field(default_factory=list, description="Advisory notes.")
    note: str = Field(default="", description="How to regenerate.")
    answer_usage: list[str] = Field(default_factory=list, description=ANSWER_USAGE)


class FactPassReport(BaseModel):
    """Outcome of one or more sidecar fact passes."""

    success: bool = Field(description="Whether every requested pass completed.")
    spec_dir: str = Field(description="The spec directory.")
    passes_run: list[str] = Field(
        description=(
            "Which passes ran. A pass in `skipped_offline` is listed too, though it asked nothing."
        )
    )
    rows_written: dict[str, int] = Field(
        default_factory=dict,
        description=(
            "pass -> rows in its sidecar after the merge: the table's length, not what this run "
            "wrote. Compare `rows_before`."
        ),
    )
    rows_before: dict[str, int | None] = Field(
        default_factory=dict,
        description="pass -> rows in its sidecar just before it ran; null when there was no file.",
    )
    covered: dict[str, list[str]] = Field(
        default_factory=dict,
        description=(
            "pass -> what it found. A pass in `skipped_offline` asked nothing, so its `[]` here "
            "is not an answer, and its `missing` is unasked."
        ),
    )
    missing: dict[str, list[str]] = Field(
        default_factory=dict,
        description=(
            "pass -> what it could not cover. Absence here is not proof of absence. For a pass "
            "in `skipped_offline` nothing was asked: `frequencies` lists every allele it would "
            "have asked (resolved alleles and model-term probes) that its sidecar has no row for, "
            "UNASKED rather than absent, and the others give `[]`."
        ),
    )
    # RM173: the three below are upstream's own distinctions, carried per pass. A pass whose
    # result has no such field is absent from the dict, never `[]`: ClinGen's dosage result
    # reports none of them, and an empty list would read as "nothing unanswered".
    unanswered: dict[str, list[str]] = Field(
        default_factory=dict,
        description=(
            "pass -> alleles gnomAD answered with an error rather than a record or an absence "
            "(`frequencies` only). No row was written and they are NOT in `missing`: nothing was "
            "established, and a plain re-run asks them again. Under best effort the pass still "
            "counts as run (`success` is per pass); strict refuses such a run. Absent for a pass "
            "in `skipped_offline`, which asked nothing."
        ),
    )
    uncovered: dict[str, list[str]] = Field(
        default_factory=dict,
        description=(
            "pass -> alleles gnomAD does not cover (`frequencies` only): never askable, so a "
            "standing answer, neither an absence nor an outage. A re-run changes nothing. Absent "
            "for a pass in `skipped_offline`."
        ),
    )
    unconsulted: dict[str, list[str]] = Field(
        default_factory=dict,
        description=(
            "pass -> genes no constraint route answered (`gene_metrics` only): offline with no "
            "snapshot, or the live route answered with an error. They are in `missing` too, but "
            "for them `missing` means unasked, not that gnomAD has no constraint. Absent for a "
            "pass in `skipped_offline`."
        ),
    )
    # RM176: the rest of what the passes report, absent for a pass whose result lacks it.
    sources: dict[str, list[str]] = Field(
        default_factory=dict,
        description=(
            "pass -> the `source` values the rows of its sidecar name after the merge "
            "(`frequencies`, `gene_metrics`). The whole table, not what this run asked, and not "
            "the module's licensing/sources table."
        ),
    )
    model_frequency_differences: dict[str, list[str]] = Field(
        default_factory=dict,
        description=(
            "pass -> model terms whose stated `effect_allele_frequency` differs from gnomAD's "
            "global frequency (`frequencies` only), in upstream's words. A source disagreeing "
            "with an authored value: check cohort, strand and the effect allele, and either side "
            "may be wrong. `[]` is not agreement: upstream skips ambiguous placements and terms "
            "with no resolved global row, and counts none of them."
        ),
    )
    dataset: dict[str, str] = Field(
        default_factory=dict,
        description=(
            "pass -> the release of its source it read (`dosage`: the ClinGen curation list). "
            "Absent when the pass read none, e.g. skipped offline."
        ),
    )
    mode: str = Field(default="best_effort", description="strict | best_effort, as passed.")
    declared_use_applied_to: list[str] = Field(
        default_factory=list,
        description=(
            "Which passes consumed `use`. Only `dosage` reads a licence-bearing source; the "
            "others take none, so `use` is silently irrelevant to them — named rather than hidden."
        ),
    )
    skipped_offline: list[str] = Field(
        default_factory=list, description="Passes that did nothing because the network was off."
    )
    unreachable: dict[str, str] = Field(
        default_factory=dict,
        description=(
            "pass -> why its source never answered. This is NOT `missing`: a gene gnomAD has no "
            "entry for and a gene gnomAD never answered about both leave the sidecar row absent, "
            "and only this field tells them apart. A pass named here asked nothing, so its "
            "`covered: []` is silence rather than a negative result."
        ),
    )
    failed: dict[str, str] = Field(
        default_factory=dict,
        description=(
            "pass -> why it failed on something that is not an outage: a table that will not "
            "load, a refused licence declaration. The source answered; the problem is here."
        ),
    )
    warnings: list[str] = Field(default_factory=list, description="Advisory notes.")
    note: str = Field(default="", description="How to regenerate.")


class GwasSummaryStatsReport(BaseModel):
    """Outcome of the summary-statistics pass: named studies' tests of this module's variants.

    One row per (study, module variant, allele pair) in `gwas_summary_stats.csv`, a null result
    included: the only table that can say *tested, and nothing was found*. Nothing here is an
    authored cell, and no column of it is a candidate for `weight`.
    """

    success: bool = Field(description="Whether the pass completed.")
    spec_dir: str = Field(description="The spec directory.")
    mode: str = Field(
        description=(
            "strict | best_effort. Strict refuses the whole run, before any write, when a study "
            "could not be read or a matched line holds a cell the format cannot store."
        )
    )
    offline: bool = Field(description="Whether the offline ceiling was in force.")
    studies: list[str] = Field(description="The study accessions asked, as given.")
    rows: int | None = Field(
        default=None,
        description=(
            "Rows in gwas_summary_stats.csv after the merge, existing ones included. `null` means "
            "nothing counted them: the pass failed, or it was a no-op offline."
        ),
    )
    read: dict[str, str] | None = Field(
        default=None,
        description="Study → `indexed` (range reads) or `streamed` (whole file), per study read.",
    )
    unread: dict[str, str] | None = Field(
        default=None,
        description=(
            "Study → why it was not read. No row was written for it and its variants are "
            "unchecked, never absent."
        ),
    )
    unread_reasons: dict[str, str] | None = Field(
        default=None,
        description=(
            "Study → one word for why it was not read, upstream's closed vocabulary "
            "(`SUMMARY_STATS_UNREAD_REASONS`: e.g. `unreachable`, `time_limit`, `too_large`, "
            "`not_published`). The same accessions as `unread`, whose sentence says the rest."
        ),
    )
    terms: dict[str, str | None] | None = Field(
        default=None,
        description=(
            "Study → the licence its live record states (a URL, or the record's own text). `null` "
            "inside means the record states none; each study is its own licence row."
        ),
    )
    found: list[str] | None = Field(
        default=None, description="`study:variant_key` pairs the study holds with these alleles."
    )
    other_alleles: list[str] | None = Field(
        default=None,
        description="Pairs whose position the study holds with other alleles only: no row.",
    )
    not_in_study: list[str] | None = Field(
        default=None,
        description='Pairs the study does not hold at all. **Never "no effect"**: untested.',
    )
    unreadable: list[str] | None = Field(
        default=None,
        description="Pairs whose window held a line of another width than the header: unknown.",
    )
    off_build: list[str] | None = Field(
        default=None,
        description="Module variants resolved on a build other than GRCh38, not asked.",
    )
    unplaced: list[str] | None = Field(
        default=None,
        description=(
            "Module variants with no GRCh38 position and allele pair in resolution.csv, not asked: "
            "run enrich_module first."
        ),
    )
    withheld: dict[str, int] | None = Field(
        default=None,
        description="Matched lines not written because the format cannot hold a cell, by column.",
    )
    p_value_underflows: int | None = Field(
        default=None,
        description="Rows kept with `p_value_num` withheld: a p-value below float64's range.",
    )
    bytes_read: int | None = Field(
        default=None,
        description="Body bytes received from the Catalog and its FTP host: what the run cost.",
    )
    declared_use: str = Field(description="The licence position you declared, recorded per study.")
    skipped_offline: bool = Field(default=False, description="True: offline, nothing was asked.")
    warnings: list[str] = Field(default_factory=list)
    note: str = Field(default="", description="How to read the table, and what it is not.")


class GwasReport(BaseModel):
    """Outcome of the GWAS Catalog pass — published effect sizes in `gwas_effects.csv`.

    One row per published **association**, not per variant: a well-studied
    variant carries dozens across different traits and papers. Nothing here is
    an authored cell, and `weight` is not among the columns it fills.
    """

    success: bool = Field(description="Whether the pass completed.")
    spec_dir: str = Field(description="The spec directory.")
    mode: str = Field(
        description=(
            "strict | best_effort. Under strict this pass escalates on the CATALOG's shape — "
            "`unusable`, `p_value_underflows` or `unparsed_effects` — never on `missing`, and "
            "never on anything "
            "you authored. A strict failure here is not a verdict on the module."
        )
    )
    offline: bool = Field(description="Whether the offline ceiling was in force.")
    rows: int | None = Field(
        default=None,
        description=(
            "Rows in gwas_effects.csv after the merge, existing ones included. **`null` means "
            "nothing counted them**, never zero rows: the pass failed, or it skipped offline "
            "and any existing file kept whatever it already held."
        ),
    )
    # F318: the three lists are null on a failed pass, as the counters are. An empty list is an
    # answer ("nothing went unchecked"), and on a pass that raised before reporting nothing was.
    covered: list[str] | None = Field(
        default=None,
        description=(
            "rsIDs the Catalog served at least one association for. `null` when the pass failed "
            "before reporting or skipped offline, never an empty answer."
        ),
    )
    unanswered: list[str] | None = Field(
        default=None,
        description=(
            "rsIDs whose Catalog pages timed out (enricher 0.13, RM606): in neither `covered` "
            "nor `missing`, with no row written. Unchecked, never absent; a re-run asks again. "
            "`null` when the pass failed before reporting or skipped offline: then every rsID "
            "is unchecked."
        ),
    )
    missing: list[str] | None = Field(
        default=None,
        description=(
            "`null` when the pass failed before reporting or skipped offline. "
            "rsIDs the Catalog holds nothing for. **Not a shortfall** — no genome-wide "
            "association has been published for them, which is itself a fact about the variant, "
            "and each one is written as a `not_found` row rather than left silent. True of most "
            "clinically authored variants, which is why strict does not escalate on it."
        ),
    )
    requests_made: int | None = Field(
        default=None,
        description=(
            "Requests actually issued against EBI: a request per page of associations for each "
            "variant, plus one per distinct study they name for its ancestry. This is somebody "
            "else's rate limit. `null` when the pass failed before anything was counted."
        ),
    )
    requests_saved: int | None = Field(
        default=None,
        description=(
            "Requests a cache hit avoided. Often 0 — associations rarely share studies — and "
            "`null` when the pass failed before anything was counted."
        ),
    )
    p_value_underflows: int | None = Field(
        default=None,
        description=(
            "Associations whose p-value the Catalog reports below float64's range (it publishes "
            "0.0), so the queryable number is withheld and the verbatim `p_value` string keeps "
            "what the source said. The rows are all present. Not an authoring mistake — strict "
            "escalates on it because the artifact holds less than the Catalog published. `null` "
            "means the pass failed before anything was counted — read `warnings`, which carries "
            "upstream's own message and its counts."
        ),
    )
    unparsed_effects: int | None = Field(
        default=None,
        description=(
            "Associations whose effect string this pass could not read (RM354), so their effect "
            "columns are withheld while the row is kept. The Catalog's shape, not an authoring "
            "mistake; strict escalates on it too. `null` means the pass failed before anything "
            "was counted."
        ),
    )
    unusable: int | None = Field(
        default=None,
        description=(
            "Associations the Catalog served without an id this pass can key on, so they are in "
            "no row. Counted rather than logged, and the other reason strict escalates. `null` "
            "means nothing counted them, not that there were none."
        ),
    )
    associations_without_effect_allele: int | None = Field(
        default=None,
        description=(
            "`null` when the pass failed before reporting or skipped offline (F321). "
            "Of the associations recorded (`not_found` rows excluded), how many name no effect "
            "allele: the Catalog wrote `rs…-?`, meaning the study never established which allele "
            "carries the effect. Real evidence that has NO direction applicable to a genotype. "
            "Measured at 33 of 186 on one real module — read it before treating any of these "
            "effects as a weight."
        ),
    )
    effect_units: list[str] | None = Field(
        default=None,
        description=(
            "`null` when the pass failed before reporting or skipped offline (F321). "
            "Every distinct `effect_unit` in the table, sorted. Free text, kept verbatim "
            "including the Catalog's uninformative 'unit'. More than one means these betas are "
            "on different and possibly uninterpretable scales, so they do not combine — 12 "
            "distinct values on one real variant. This is why `weight` stays yours."
        ),
    )
    study_facts: bool = Field(
        default=True,
        description=(
            "Whether each association's study and trait links were followed. False drops pmid, "
            "trait, trait_efo_id, ancestry and study_accession to null for two thirds of the "
            "request budget — and the merge is keyed on `association_id`, so a later run WILL "
            "NOT backfill them. Delete the file to re-derive with study facts."
        ),
    )
    declared_use: str = Field(
        default="unstated",
        description=(
            "What was recorded on the licence row. It gates nothing here: EMBL-EBI names no "
            "licence, so `commercial_use` is written UNKNOWN rather than permitted, and the "
            "terms of the thousands of publications the Catalog summarizes are not settled by it."
        ),
    )
    skipped_offline: bool = Field(
        default=False,
        description=(
            "True means the pass did NOTHING: offline, and no local `gwas_catalog` lane could "
            "answer (`skipped_reason` says which), so nobody was asked and any existing "
            "gwas_effects.csv is unchanged. Offline with a lane, this is false and the rows "
            "come from the lane's release."
        ),
    )
    skipped_reason: str | None = Field(
        default=None,
        description=(
            "Upstream's reason for an offline skip (RM607): no lane on this machine, or one "
            "that cannot answer. Null whenever `skipped_offline` is false."
        ),
    )
    warnings: list[str] = Field(
        default_factory=list, description="Advisory notes, aggregated by reason with a count."
    )
    note: str = Field(default="", description="How to regenerate, and what this table is not.")


# --------------------------------------------------------------------------- #
# Refreshing a derived sidecar (refresh.py)
# --------------------------------------------------------------------------- #
class SidecarRow(BaseModel):
    """One row of a derived sidecar, as it was read, with what is known about it.

    Cells travel as the **text they were**, never re-serialized from the parsed
    model: a float written `1.00` stays `1.00`, so nothing in a report or a
    reapply can silently reformat a value the author or the pass wrote.
    """

    subject: str = Field(
        description=(
            "The row's subject key — canonical JSON of the columns that decide whether two rows "
            "are the SAME row. Which columns those are is reported once per call in "
            "`subject_fields`; read it before reading this."
        )
    )
    fact_key: str = Field(
        description=(
            "Canonical JSON of the row's FACT columns with nulls dropped — the same normalization "
            "`integrity.fact_signature` hashes. Two rows with equal fact keys are the same fact, "
            "whoever wrote them: provenance (`source`, `status`, `fetched_at`) is outside every "
            "fact set except `sources.csv`'s, where `source` is the row's own subject."
        )
    )
    source: str | None = Field(
        default=None,
        description=(
            "The row's `source` cell, verbatim. `null` means the column was empty, which is not "
            "the same as a source named `''`."
        ),
    )
    source_proves_authored: bool | None = Field(
        default=None,
        description=(
            "Whether `source` is a value NO row of the freshly derived table uses — which proves "
            "the row was not written by this pass, so a human put it there. `false` means the "
            "value is one the fetcher also writes, which proves nothing either way. **`null` "
            "means the question could not be put** (the re-derived table named no sources at all), "
            "and a question that could not be put is not a question answered `false`."
        ),
    )
    cells: dict[str, str] = Field(
        default_factory=dict,
        description="The row's cells as text, so it can be read and, if wanted, pasted back.",
    )


class SidecarConflict(BaseModel):
    """A subject present in both copies whose facts differ. **Not resolvable here.**"""

    subject: str = Field(description="The subject both sides describe.")
    captured: list[SidecarRow] = Field(
        description="The rows the captured copy held for this subject."
    )
    rederived: list[SidecarRow] = Field(
        description="The rows the fresh derivation holds for this subject."
    )
    differing_fact_fields: list[str] = Field(
        default_factory=list,
        description=(
            "Fact columns whose value set differs between the two sides — where to look first. "
            "Sorted, so two runs of the same conflict read the same."
        ),
    )
    unresolvable: str = Field(
        description=(
            "Why this is left alone. Two data points cannot separate an author's cell edit from an "
            "upstream revision, so nothing here guesses, prefers a side or merges. Read the two "
            "lists and decide; the captured copy is on disk at `capture` for as long as you "
            "keep it."
        )
    )


class SubjectDriftEntry(BaseModel):
    """One re-asked subject whose recorded and fresh facts differ (upstream's `SubjectDrift`)."""

    variant_key: str = Field(description="The subject, as `resolution.csv` keys it.")
    case: str | None = Field(
        default=None,
        description="Upstream's name for how the facts moved (`rederive_words.DRIFT_CASES`), "
        "passed through as it answered.",
    )
    respelled: bool | None = Field(
        default=None,
        description="True: the same alleles spelled another way. False: a different answer "
        "from the source. Null: nothing this run held could tell, which is neither.",
    )
    before: str = Field(description="The recorded fact columns, as upstream renders them.")
    after: str = Field(description="The fresh fact columns, as upstream renders them.")


class SidecarRefreshReport(BaseModel):
    """What a non-destructive re-derivation of one sidecar found, kept and refused.

    Three row buckets are three fields on purpose: `only_in_capture`,
    `only_in_rederived` and `conflicts` answer three different questions, and one
    list with a type tag would let a reader collapse them into "things that
    changed" — which is exactly the reading that turns an unresolvable conflict
    into an assumed upstream update.
    """

    success: bool = Field(
        description=(
            "Whether the cycle completed: captured, re-derived, classified, reapplied. `false` "
            "leaves the sidecar exactly as it was — see `restored` and `refused`."
        )
    )
    spec_dir: str = Field(description="The spec directory.")
    sidecar: str = Field(description="Which sidecar was refreshed.")
    read_from: str | None = Field(
        default=None,
        description=(
            "Where the sidecar actually was. A module may keep it at the spec root or under "
            "`derived/`, and the file is put back where it came from — a refresh must not migrate "
            "a module's layout as a side effect."
        ),
    )
    capture: str | None = Field(
        default=None,
        description=(
            "The durable copy of the sidecar as it was BEFORE anything was deleted, outside the "
            "spec directory. It is crash insurance and an audit trail, not part of the module: an "
            "invented file inside the spec directory is not in the registry's recognised set and "
            "would be dropped by a server-side rebuild. Nothing here deletes it — it is yours to "
            "keep or remove."
        ),
    )
    capture_verified: bool = Field(
        default=False,
        description=(
            "Whether the capture was read back and its bytes hashed equal to the original BEFORE "
            "the delete. `false` means nothing was deleted: a sidecar with no verified capture is "
            "not deleted, ever."
        ),
    )
    resumed: bool = Field(
        default=False,
        description=(
            "True when a previous run of this tool died between the delete and the reapply and "
            "this run continued from the capture it left. The capture is never overwritten while "
            "it is unfinished, which is what makes a re-run safe rather than a second loss."
        ),
    )
    restored: bool = Field(
        default=False,
        description=(
            "True when the captured bytes were put back verbatim because the re-derivation could "
            "not be trusted — the source was unreachable, a pass did nothing, or it produced an "
            "empty table. Classifying against a partial derivation would report every real row as "
            "one upstream withdrew."
        ),
    )
    refused: str | None = Field(
        default=None,
        description=(
            "Why the cycle stopped, in full. Present whenever `success` is false. A refusal here "
            "is the tool declining to delete or to classify on evidence it does not have."
        ),
    )
    offline: bool = Field(
        default=False,
        description=(
            "The effective offline ceiling (`JMC_OFFLINE` OR the argument). A refresh needs the "
            "source: offline it would compare the file against a local cache, which answers a "
            "different question, so it refuses rather than producing an empty re-derivation that "
            "reads like 'upstream has nothing'."
        ),
    )
    passes_run: list[str] = Field(
        default_factory=list,
        description=(
            "The upstream pass functions that re-derived the table. More than one where more than "
            "one writes it: `gene_metrics.csv` is written by the constraint pass AND by the dosage "
            "pass, so refreshing it without both would re-derive half a table and report the other "
            "half as withdrawn."
        ),
    )
    passes_not_asked: list[str] = Field(
        default_factory=list,
        description=(
            "Passes that did not run (their source did not answer, or its local copy could not "
            "be opened), each with the reason, where that did not stop "
            "the refresh: the captured table held no row that pass writes, so nothing could read "
            "as withdrawn. Rows it would have added are absent, so ask it again once it answers."
        ),
    )
    declared_use_applied_to: list[str] = Field(
        default_factory=list,
        description=(
            "Which of the passes consumed `use`. The rest read no licence-bearing source, so the "
            "argument is irrelevant to them — named rather than left looking universal."
        ),
    )
    fact_fields: list[str] = Field(
        default_factory=list,
        description=(
            "The table's fact columns, from the format's own `*_FACT_FIELDS` tuple. Row identity "
            "here is derived from this and never from a written-down column list."
        ),
    )
    subject_fields: list[str] = Field(
        default_factory=list,
        description=(
            "The columns used as the row's subject: the fact columns the row model marks REQUIRED. "
            "Derived from the live models, and reported because it is an approximation — each "
            "pass's own merge key is a local expression inside the pass and is published nowhere "
            "(filed upstream). Where it is coarser than the real key it reports MORE rows as "
            "conflicting, which is the direction that repairs less."
        ),
    )
    fact_signature_before: str | None = Field(
        default=None,
        description="The table's fact signature as captured, from `integrity.fact_signature`.",
    )
    fact_signature_after: str | None = Field(
        default=None, description="The fact signature of the file this run leaves behind."
    )
    signature_moved: bool | None = Field(
        default=None,
        description=(
            "Whether the fact signature changed. **This is the canary**: a moved signature with no "
            "reapplied row and no conflict means the upstream source changed its answer, which is "
            "the only drift detector this format has. `null` means one of the two could not be "
            "computed, and is never a 'no'."
        ),
    )
    scoped_to: list[str] | None = Field(
        default=None,
        description="The subjects a scoped re-derive (`subjects`) re-asked, or null for a "
        "whole-table refresh. Scoped, every other row is carried byte for byte, so "
        "`signature_moved` speaks for these subjects only.",
    )
    reasked: list[str] | None = Field(
        default=None,
        description="Upstream's own list of the recorded subjects it compared (`reasked`); "
        "null on a whole-table refresh. A named subject recorded and not here was not asked.",
    )
    drift: list[SubjectDriftEntry] | None = Field(
        default=None,
        description="Each re-asked subject whose facts moved, in upstream's words; empty when "
        "none moved, null when no scoped re-derive ran.",
    )
    rows_before: int | None = Field(
        default=None, description="Rows in the captured copy. `null` when there was no copy."
    )
    rows_rederived: int | None = Field(
        default=None, description="Rows the pass wrote before anything was put back."
    )
    rows_after: int | None = Field(
        default=None, description="Rows in the file this run leaves behind."
    )
    only_in_capture: list[SidecarRow] = Field(
        default_factory=list,
        description=(
            "Rows whose SUBJECT the fresh derivation does not mention at all. Either the author "
            "added them or the source withdrew them, and `source_proves_authored` is what "
            "separates the two. The proven ones are in `reapplied`."
        ),
    )
    only_in_rederived: list[SidecarRow] = Field(
        default_factory=list,
        description=(
            "Rows on subjects the captured copy did not have. The source added these. Empty on "
            "a first fill: with no copy there is nothing to compare; `rows_rederived` counts."
        ),
    )
    conflicts: list[SidecarConflict] = Field(
        default_factory=list,
        description=(
            "Subjects both copies describe with differing facts. **Nothing here is resolved, "
            "merged or preferred** — see each entry's `unresolvable`. A `source_proves_authored` "
            "row inside one narrows what happened and is still not acted on: proving who wrote a "
            "row does not settle which of two answers about the world is right."
        ),
    )
    reapplied: list[SidecarRow] = Field(
        default_factory=list,
        description=(
            "Rows put back into the refreshed file: exactly the `only_in_capture` rows whose "
            "`source` proves a human wrote them. Their original cells are appended verbatim, so no "
            "value is re-rendered. Everything else was reported and left out."
        ),
    )
    withheld: list[SidecarRow] = Field(
        default_factory=list,
        description=(
            "`only_in_capture` rows NOT put back, because nothing proves who wrote them: the "
            "source may simply have withdrawn the row. They are in the capture if you want them."
        ),
    )
    no_longer_authored: int = Field(
        default=0,
        description=(
            "Of `withheld`, the rows whose subject no authored table names any more: the "
            "author removed it, the source withdrew nothing. Counted generously toward zero: "
            "any identity found in any authored table counts as still named."
        ),
    )
    listing_truncated: bool = Field(
        default=False,
        description=(
            "True when a row list was capped for size. The COUNTS above are always complete; only "
            "the listings are cut, and `warnings` says by how much."
        ),
    )
    findings: list[LintFinding] = Field(
        default_factory=list,
        description=(
            "Upstream findings, `level` preserved verbatim — a parse error in either copy arrives "
            "as `error` and is why the cycle refused."
        ),
    )
    warnings: list[str] = Field(
        default_factory=list, description="Advisory notes, aggregated by reason with a count."
    )
    next_step: str = Field(default="", description="What to do with this result.")
    note: str = Field(
        default="",
        description="What this tool does not decide, and what a moved signature means.",
    )
    produced_by: SchemaVersions = Field(description=_PRODUCED_BY_WHY)
    answer_usage: list[str] = Field(default_factory=list, description=ANSWER_USAGE)
    on_this_surface: list[str] = Field(default_factory=list, description=_ON_THIS_SURFACE)

    @model_validator(mode="after")
    def _map_cli_commands(self) -> SidecarRefreshReport:
        # `refused` carries upstream's sentence when a pass refused ("run `just-dna-enricher
        # enrich` first"), which the other reports' `errors` would hold (F199). `findings` map
        # themselves, one `LintFinding.on_this_surface` each.
        if not self.on_this_surface:
            refused = [self.refused] if self.refused else []
            self.on_this_surface = cli_map.for_messages([*refused, *self.warnings])
        return self


# --------------------------------------------------------------------------- #
# Overrides — the record behind a value that outranks a source (RM16)
# --------------------------------------------------------------------------- #
class PruneResult(BaseModel):
    """A keep-list applied to one authored table: what stayed, what went, where it is kept."""

    table: str = Field(description="The authored table the keep-list was applied to.")
    key_column: str = Field(
        description=(
            "What the keep-list was matched against: `variant identity` (rsID, "
            "`chrom:start:ref[:alts]` or `variant_key`), or the one column named."
        )
    )
    dry_run: bool = Field(description="True when nothing was captured, written or logged.")
    rows_before: int = Field(description="Rows in the table before the trim.")
    kept: int = Field(description="Rows kept: those the keep-list names, plus `unkeyed_kept`.")
    dropped: int = Field(description="Rows removed, or that a real run would remove.")
    dropped_keys: list[str] = Field(
        default_factory=list,
        description=(
            "Distinct keys of the dropped rows (by identity: the rsID, else the allele key), "
            "sorted, at most 50; `dropped_keys_truncated` says when there are more."
        ),
    )
    dropped_distinct: int = Field(default=0, description="How many distinct keys were dropped.")
    dropped_keys_truncated: bool = Field(
        default=False, description="True when `dropped_keys` lists only the first 50."
    )
    blank_key_rows: int = Field(
        default=0,
        description=(
            "With `key_column`: dropped rows with an empty key cell. Put `\"\"` in `keep` to "
            "keep them; counted apart in case dropping them was not what the list meant."
        ),
    )
    unkeyed_kept: int = Field(
        default=0,
        description=(
            "By identity: rows naming no variant (a study citing the module as a whole), "
            "kept because a list of variants does not decide them."
        ),
    )
    unmatched_keep: list[str] = Field(
        default_factory=list,
        description=(
            "Keep-list values that match no row, sorted. A typo here drops the row it meant "
            "to keep, so a real run refuses on any of these unless `allow_unmatched`."
        ),
    )
    ambiguous_keep: dict[str, list[str]] = Field(
        default_factory=dict,
        description=(
            "Keep values that reach more than one allele (`chrom:start:ref` at a multi-allelic "
            "position), each with the alleles. Always refused: name the allele you keep."
        ),
    )
    orphaned_studies: int | None = Field(
        default=None,
        description=(
            "`studies.csv` rows this trim leaves citing no row of any locus table, matched "
            "as `validate_module`'s `study_variant_orphan` joins. `null` when not counted "
            "(see `orphans_not_counted`), never zero."
        ),
    )
    orphaned_study_keys: list[str] = Field(
        default_factory=list,
        description=(
            "The variants those studies cite, sorted, at most 50; "
            "`orphaned_study_keys_truncated` says when there are more."
        ),
    )
    orphaned_study_keys_distinct: int | None = Field(
        default=None,
        description="How many distinct variants those studies cite; `null` when not counted.",
    )
    orphaned_study_keys_truncated: bool = Field(
        default=False, description="True when `orphaned_study_keys` lists only the first 50."
    )
    orphans_not_counted: str | None = Field(
        default=None, description="Why `orphaned_studies` is null."
    )
    next_step: str | None = Field(default=None, description="What the trim leaves to do.")
    capture: str | None = Field(
        default=None,
        description=(
            "Where the table's bytes were copied, read back and hash-verified before anything "
            "was rewritten. Outside the spec directory, never inside it."
        ),
    )
    logged_to: str | None = Field(
        default=None, description="The authoring log that got one table-scope record."
    )
    record: OverrideRecord | None = Field(
        default=None, description="The table-scope record written, when one was."
    )
    refused: str | None = Field(
        default=None,
        description=(
            "Why nothing was touched. A dry run answers here what the real run would refuse; "
            "a capture that fails to verify is known only on a real run."
        ),
    )


class OverrideResult(BaseModel):
    """What was recorded, and where it went. Nothing here makes a check pass."""

    written_to: str = Field(description="The provenance.json this landed in.")
    logged_to: str = Field(
        description="The authoring log. It travels with the module and publishes with the compile."
    )
    replaced_existing: bool = Field(
        description="Whether a record for this (variant_key, field) was already on file. "
        "Replacing one is legitimate — a judgement can be revised — and it is reported "
        "rather than silent, because the previous reason is gone. Always false for a "
        "table-scope move: each one is its own record."
    )
    record: OverrideRecord = Field(description="Exactly what was written.")
    note: str = Field(description="What this does and does not do.")


class QuoteWriteResult(BaseModel):
    """One `provenance_quote` written, cleared or refused (RM149, F45)."""

    key: str = Field(description="The variant named, as given.")
    pmid: str = Field(description="The PMID the row cites.")
    rows_matched: int = Field(description="`studies.csv` rows citing that PMID for that variant.")
    rows_written: int = Field(
        default=0,
        description="Rows whose cell changed. 0 on a refusal or when it already held this.",
    )
    refused: str | None = Field(
        default=None, description="Why nothing was written. Null when the write went through."
    )
    text_source: str | None = Field(
        default=None,
        description="What the quote was checked against: `fulltext`, `pmc_bioc` or `abstract`, as "
        "`fetch_fulltext` names it. Null for a clear, and when nothing was retrieved.",
    )
    verbatim: bool | None = Field(
        default=None,
        description="Whether the quote is in that text, whitespace- and case-insensitively, the "
        "test `quotes_found` applies. Null when it was not asked (a clear, nothing retrieved).",
    )
    title: str | None = Field(
        default=None, description="The article's title as PubMed gives it. Null when not read."
    )
    previous_quotes: list[str] = Field(
        default_factory=list,
        description="The distinct non-empty quotes the written rows held before. They are in the "
        "capture too.",
    )
    curator: str | None = Field(
        default=None, description="The `curator` cell as written on the matched rows."
    )
    capture: str | None = Field(
        default=None,
        description="The verified copy of `studies.csv` taken before it was rewritten, outside the "
        "spec directory.",
    )
    logged_to: str | None = Field(
        default=None, description="The authoring log, when a line went in."
    )
    findings: list[LintFinding] = Field(
        default_factory=list, description="What the fulltext and title lookups said on the way."
    )
    note: str = Field(default="", description="What this write does and does not show.")


class LogoPlacement(BaseModel):
    """One logo placed, kept or refused in a spec directory (RM164)."""

    placed: str | None = Field(
        default=None, description="The file written in the spec directory. Null when nothing was."
    )
    refused: str | None = Field(
        default=None, description="Why nothing was written. Null when the logo went in."
    )
    kind: str | None = Field(
        default=None, description="`png` or `jpeg`, read from the bytes, never the file name."
    )
    width: int | None = None
    height: int | None = None
    has_alpha: bool | None = Field(
        default=None, description="Whether the image carries transparency. Null when not read."
    )
    size: int | None = Field(default=None, description="Bytes.")
    sha256: str | None = Field(
        default=None, description="As `manifest.logo.sha256` will carry it after a compile."
    )
    present: list[str] = Field(
        default_factory=list,
        description="Logo files the spec directory held before, in discovery order: the first is "
        "the one a compile ships.",
    )
    replaced: list[str] = Field(
        default_factory=list,
        description="The logo files removed to make room, each captured first.",
    )
    captures: list[str] = Field(
        default_factory=list,
        description="Verified copies of the replaced logos, outside the spec directory.",
    )
    warnings: list[str] = Field(
        default_factory=list, description="Worth a look before the picture travels; none refused."
    )
    logged_to: str | None = Field(
        default=None, description="The authoring log, when a line went in."
    )
    next_step: str = Field(default="", description="What to do with it now.")


class ReviewQueue(BaseModel):
    """The overridden rows, ranked worst-first. Offline; the archive half is partial."""

    spec_dir: str = Field(description="The module read.")
    total: int = Field(description="Records on file.")
    unbound: int = Field(
        description="Records whose authored cell has **changed** since — the reason no longer "
        "describes the value it is attached to. Read these first."
    )
    subject_absent: int = Field(
        default=0,
        description="Records whose cell could not be found at all: the row is gone, or "
        "`variants.csv` does not carry that column. **Not the same as unbound** — nobody edited "
        "anything, the question simply could not be put, and `still_bound` is null on these.",
    )
    table_scope: int = Field(
        default=0,
        description="Records logged against a whole table — a trim to a key set, a file "
        "removed — rather than a cell. They carry no binding and are listed, not counted "
        "as absent subjects.",
    )
    retirable: int = Field(
        description="Records whose mismatch has resolved: the archive caught up and the "
        "override was vindicated. The only such evidence this format holds."
    )
    entries: list[QueuedOverride] = Field(description="Ranked; standing and unbound first.")
    other_provenance: list[str] = Field(
        default_factory=list,
        description="Provenance items in the file that are not ours. Kept, never rewritten — "
        "another writer's record is not this tool's to discard.",
    )


# --------------------------------------------------------------------------- #
# Comparing two spec directories (RM19)
# --------------------------------------------------------------------------- #
class ComparedSide(BaseModel):
    """One side of a comparison, as it was read."""

    path: str = Field(description="The spec directory.")
    genome_build: str | None = Field(
        default=None, description="What it declares. null when no spec file could be read."
    )
    tables: int = Field(description="Authored tables found on disk.")


class FrameVerdict(BaseModel):
    """The declared-build comparison. Read this before any row count."""

    left_build: str | None
    right_build: str | None
    verdict: str = Field(description="`same` | `moved` | `unknown`.")
    note: str = Field(
        description="When the builds differ the row counts below are **not comparable** rather "
        "than clean: identical coordinate rows on two assemblies describe different loci, and the "
        "reassuring answer is the dangerous one."
    )


class ChangeGroupOut(BaseModel):
    """Rows that changed **in the same set of columns** — one fact, once."""

    columns: list[str] = Field(description="The columns that differ, sorted.")
    rows: int = Field(description="How many rows changed in exactly this set.")
    examples: list[dict] = Field(
        description="A few keys with their before/after cells, truncated. For the raw cells, "
        "run `diff` — this tool deliberately does not reproduce it."
    )


class TableComparison(BaseModel):
    """One authored table, at the table and row grains."""

    csv: str = Field(description="Preferred spelling.")
    identity_scope: str = Field(
        description="Which hash an edit here moves: `content_signature`, or `sources.signature` "
        "for the licensing table — which is authored and **outside** `content_signature`, so a "
        "licence edit that looks invisible is not."
    )
    presence: str = Field(description="`both` | `left_only` | `right_only` | `unknown`.")
    spelling_left: str | None = Field(default=None)
    spelling_right: str | None = Field(default=None)
    rows_left: int | None = None
    rows_right: int | None = None
    row_key: str = Field(description="`keyed` | `unkeyed`. Unkeyed rows are counted, never paired.")
    key_collisions: int = Field(
        default=0, description="Rows sharing a natural key. Only the first of each was compared."
    )
    unchanged: int | None = None
    added: int | None = None
    removed: int | None = None
    changed: list[ChangeGroupOut] = Field(default_factory=list)


class DerivedComparison(BaseModel):
    """One machine-written sidecar, compared on its **facts** rather than its bytes."""

    csv: str
    verdict: str = Field(description="`same` | `moved` | `unknown`.")
    left_signature: str | None = None
    right_signature: str | None = None
    signature_source: str = Field(
        description="Where this side's signature came from. `recomputed`: the file on disk "
        "(`compare_modules`). In `compare_to_published`, `compiled`: a scratch compile's "
        "manifest; `replayed`: rebuilt from the file because that compile refused; "
        "`unavailable`: this side has none."
    )
    rows_left: int | None = None
    rows_right: int | None = None
    reading: str | None = Field(
        default=None,
        description="What else moves this signature, where 'a source revised an answer' would "
        "overclaim (an authored licence edit, a hand-placed resolution row).",
    )


class CheckComparison(BaseModel):
    """One `verification.json` record on each side: what the check compared and found."""

    check: str
    verdict: str = Field(
        description="`same` | `moved` | `left_only` | `right_only` | `unknown`, over subjects, "
        "findings and skipped only. `moved` is not a source revising an answer: a check that "
        "compared ten rows on one side and none on the other moved too. Read the counts. "
        "`unknown`: one side's records could not be compared (see `unknown[]`); the other "
        "side's counts are still shown."
    )
    left_subjects: int | None = None
    right_subjects: int | None = None
    left_findings: int | None = None
    right_findings: int | None = None
    left_skipped: str | None = Field(default=None, description="Upstream's skip reason, verbatim.")
    right_skipped: str | None = Field(default=None, description="Upstream's skip reason, verbatim.")
    left_drafted_copies: int | None = Field(
        default=None,
        description="Rows the check left out as copies of the release it compared with "
        "(format 0.13), outside `subjects`. `0` none were copies; null not reported: a record "
        "written before 0.13, or a skipped check. Not part of the verdict.",
    )
    right_drafted_copies: int | None = Field(
        default=None, description="The same, on the right side."
    )


class MetadataDelta(BaseModel):
    """Something that moved which no identity records."""

    what: str
    left: str | None = None
    right: str | None = None
    in_hash: bool = Field(
        default=False,
        description="False throughout: the field exists to say **this moved and no hash will "
        "tell you**.",
    )


class Unknown(BaseModel):
    """One thing this report is not telling you, and why. Never a silent omission."""

    subject: str
    reason: str


class ModuleComparison(BaseModel):
    """What moved between two spec directories. Never which side is right."""

    left: ComparedSide
    right: ComparedSide
    frame: FrameVerdict
    content: str = Field(description="`same` | `moved` | `unknown`, over `content_signature`.")
    left_content_signature: str | None = None
    right_content_signature: str | None = None
    tables: list[TableComparison] = Field(default_factory=list)
    derived: list[DerivedComparison] = Field(default_factory=list)
    checks: list[CheckComparison] = Field(default_factory=list)
    metadata: list[MetadataDelta] = Field(default_factory=list)
    unknown: list[Unknown] = Field(default_factory=list)
    note: str


# --------------------------------------------------------------------------- #
# Study facts already in the module (RM22)
# --------------------------------------------------------------------------- #
class StudyFact(BaseModel):
    """What the GWAS pass already recorded about one study, for authoring `studies.csv`."""

    pmid: str | None = Field(default=None, description="PubMed id, as the Catalog reported it.")
    study_accession: str | None = Field(
        default=None, description="GWAS Catalog accession, e.g. GCST006941."
    )
    ancestry: str | None = Field(
        default=None,
        description=(
            "The studied cohort's ancestry, free text exactly as the GWAS Catalog records it "
            "('European', 'East Asian', 'Hispanic or Latin American'). It answers `studies.csv`'s "
            "free-text `population`; its coded `ancestry` wants a translation that is the "
            "author's (the tool's `note` quotes that column's description). Null means the pass "
            "ran with "
            "`study_facts` off, or the Catalog published none — NOT that the cohort is unknown "
            "to anyone, and never a reason to write a citation label into the column instead."
        ),
    )
    trait: str | None = Field(default=None, description="Reported trait, as the Catalog names it.")
    trait_efo_id: str | None = Field(default=None, description="EFO CURIE for that trait.")
    rows: int = Field(description="How many `gwas_effects.csv` rows carry this study.")


class StudyFacts(BaseModel):
    """Per-study facts read out of a module's own `gwas_effects.csv`. Writes nothing.

    Surfaced rather than filled. `population` is not redundancy-bearing, so writing
    it from here would not make any check vacuous — but a study carries several
    ancestries and `ancestry` is a joined string, so which of them belongs in a
    given row is a judgement, and the discriminator says surface it.
    """

    spec_dir: str = Field(description="The spec directory read.")
    studies: list[StudyFact] = Field(
        default_factory=list, description="One entry per distinct study."
    )
    with_ancestry: int = Field(description="How many of them carry an ancestry.")
    not_found_rows: int = Field(
        default=0,
        description=(
            "`gwas_effects.csv` rows the Catalog answered `not_found` (no association for that "
            "variant). They name no study and are not in `studies`."
        ),
    )
    studies_csv_pmids: int | None = Field(
        default=None,
        description="Distinct PMIDs `studies.csv` cites; null when there is no `studies.csv`.",
    )
    joined_pmids: int | None = Field(
        default=None,
        description=(
            "How many of those PMIDs are among `studies`. Zero means the GWAS studies are not "
            "the papers the module cites; null means no join was attempted."
        ),
    )
    note: str = Field(description="What was read, and what it does and does not settle.")


# --------------------------------------------------------------------------- #
# Comparison against a published version (RM19)
# --------------------------------------------------------------------------- #
class FileDelta(BaseModel):
    """One authored file, local bytes against the bytes the published manifest recorded."""

    name: str = Field(description="The authored file, as the manifest names it.")
    verdict: str = Field(
        description=(
            "`same` | `moved` | `only_local` | `only_published` | `unknown`. `only_local` is a "
            "file present here and absent from the published inputs (added since, or one the "
            "published compiler did not hash); `only_published` one the publish recorded and "
            "this directory lacks. **Subordinate to `content`, always.** Byte equality "
            "is decisive — an identical hash is an identical file. Byte INEQUALITY means almost "
            "nothing on its own: a CRLF, a reordered column, a reordered row and `1.00` written "
            "as `1.0` each move this and leave `content_signature` exactly where it was. Use "
            "this to decide which files to look at, never to claim a content change."
        )
    )
    local_sha256: str | None = Field(default=None, description="Local digest, or null if absent.")
    published_sha256: str | None = Field(
        default=None,
        description="What the published manifest recorded, or null if it carried none.",
    )


class PublishedComparison(BaseModel):
    """This spec directory against one published version's manifest. No download.

    Over the network, one or two bounded GETs and nothing else: `resolve_version` when the version
    is `latest`, then the manifest. One local compile into a scratch folder gives
    this side's fact signatures. It never fetches the published module's
    authored rows, so it can say *whether* content differs and never *which rows*
    — the handover for that is named in `next_step`.
    """

    spec_dir: str = Field(description="The local spec directory.")
    canonical_id: str = Field(description="namespace/name@version, as resolved.")
    target: str = Field(description="Which registry instance answered.")
    content: str = Field(
        description=(
            "`same` | `moved` | `unknown` on `content_signature` — the exact content verdict, "
            "and the first thing to read. `same` means every authored row matches what was "
            "published, whatever the per-file hashes below say."
        )
    )
    local_content_signature: str | None = Field(default=None)
    published_content_signature: str | None = Field(default=None)
    frame: FrameVerdict = Field(
        description=(
            "Declared genome build on each side. When these differ, nothing below is comparable."
        )
    )
    files: list[FileDelta] = Field(
        default_factory=list, description="Per-authored-file byte comparison. Read `content` first."
    )
    facts: list[DerivedComparison] = Field(
        default_factory=list,
        description=(
            "Every fact signature the published manifest carries (right) against this spec's "
            "own (left), over the rows a compile hashes. A moved fact signature with "
            "unchanged content is the canary: a source revised an answer under you, unless the "
            "row's `reading` names what else moves it."
        ),
    )
    checks: list[CheckComparison] = Field(
        default_factory=list,
        description=(
            "This spec's `verification.json` records (left) against the ones the published "
            "manifest carries (right): what each check compared and found. When `content` is "
            "not `same` the two sets describe different bytes, so `moved` is expected there."
        ),
    )
    metadata: list[MetadataDelta] = Field(
        default_factory=list,
        description="What differs outside every hash — readme, closure, compiler version.",
    )
    unknown: list[Unknown] = Field(
        default_factory=list,
        description="What could not be compared, and why. Never a silent omission.",
    )
    next_step: str = Field(description="How to get row-level detail, if the verdict warrants it.")
    note: str = Field(description="What this report does and does not claim.")


# --------------------------------------------------------------------------- #
# Logs, read before they are published (RM25)
# --------------------------------------------------------------------------- #
class LogFinding(BaseModel):
    """One thing in one log the author may not mean to publish."""

    log: str = Field(description="The log file, relative to the spec directory.")
    kind: str = Field(
        description=(
            "`absolute_path` | `credential_shaped` | `very_long_line` | `large_file`. Named "
            "rather than scored: this is not a secret scanner and the question is narrow — "
            "would the author be surprised to see this in the catalog?"
        )
    )
    line: int | None = Field(
        default=None, description="1-based line, or null for a whole-file finding."
    )
    detail: str = Field(description="What was found, and why it is worth a second look.")


class LogReview(BaseModel):
    """Every log a compile would sweep up, and what is in them. Changes nothing.

    **Report, never strip.** A log is a provenance record and silently editing one
    is the opposite of what it exists for. Nothing here is a refusal: publishing a
    flagged log is a legitimate decision, and it is the author's.
    """

    spec_dir: str = Field(description="The spec directory read.")
    logs: list[str] = Field(
        default_factory=list,
        description="Every file a compile would collect — `logs/**/*.log` plus top-level `*.log`.",
    )
    total_bytes: int = Field(description="What would travel to the catalog, in bytes.")
    findings: list[LogFinding] = Field(
        default_factory=list, description="Ordered by log, then line."
    )
    note: str = Field(description="What this does and does not claim.")


# --------------------------------------------------------------------------- #
# The snapshot lanes, and a derived tree built elsewhere  (RM30)
# --------------------------------------------------------------------------- #
class LaneStatus(BaseModel):
    """One snapshot lane, here or there."""

    lane: str = Field(description="The lane's name, as `caches.CACHE_LANES` declares it.")
    serves: str | None = Field(
        default=None, description="What having it gets you, in the producer's own words."
    )
    local: bool | None = Field(
        default=None,
        description="Whether this machine holds it, or **null when that cannot be asked**: "
        "its directory could not be inspected (`local_reason` says why), and null is not "
        "`false`. A directory it can read gives present-or-not, where the server has a "
        "third state: a directory holding a half-downloaded snapshot resolves as present "
        "here and then fails in the pass, which is what `JMC_SNAPSHOT_ROUTE=registry` is for.",
    )
    local_reason: str | None = Field(
        default=None,
        description="Why `local` is null when it is: the lane's directory could not be "
        "inspected here (a permission or I/O error), in the enricher's words naming the "
        "directory. Not absent: fix the directory's access, or route to the registry.",
    )
    remote: str | None = Field(
        default=None,
        description="What the instance reports: `present`, `stale`, `absent`, `partial`, "
        "`unreadable`, or null if it was not asked. `stale` (registry 0.40): held and answering, "
        "built over a parent that moved since, so it counts as held. `partial` is the one "
        "state provisioning refuses to act on rather than overwrite, so reporting it as "
        "absent would send an operator to run "
        "a pull that is going to decline. `unreadable`: the instance could not inspect it, "
        "so it is not held there; `remote_reason` gives the instance's cause and remedy.",
    )
    remote_route: str | None = Field(
        default=None,
        description="How the lane would arrive at the instance, as it reports it: `pullable` "
        "(published), `buildable` (built there) or `none`; null if it was not asked. The "
        "subject of `remote_reason`.",
    )
    remote_reason: str | None = Field(
        default=None,
        description="Beside `remote: unreadable`, why the instance could not inspect the "
        "lane; beside `remote: stale`, the instance's `stale_reason`, naming each parent that "
        "moved since the lane was built (still held: the operator rebuilds it there with "
        "`registry warm-caches --lane <name> --apply`). Otherwise why the instance would "
        "decline to acquire the lane (`licence_skip`, futile however often a pull is run), "
        "or else why nobody can pull or build it (upstream's `route_reason`), in the sentence "
        "recorded beside the lane upstream. "
        "It is about acquiring the lane, not about whether it is held: beside "
        "`remote: present` it says the instance holds a lane nobody can fetch again.",
    )
    env_var: str | None = Field(
        default=None,
        description="The variable that overrides this lane's location on this machine, "
        "or null when the installed enricher has no lane registry to name it — the "
        "variable is the lane's own attribute upstream (`S89`/RM184), deliberately, so "
        "it cannot name one the resolver ignores, and there is nothing here to guess it "
        "from.",
    )
    build_command: str | None = Field(
        default=None,
        description="How to build it here, as typed. **Not derivable from the lane "
        "name** — there is no `drug_labels build`.",
    )
    approx_mb: int | None = Field(
        default=None,
        description="Roughly what the lane stores, in MB, as the instance states it (registry "
        "0.32). Null when it was not asked, or states none.",
    )
    # F311: upstream's "here" is the instance's own box (`provisioning_closure` less what IT
    # holds), and `registry_caches` is one anonymous request that tells it nothing of this
    # machine. Rejected: filling these from this machine (two producers under one upstream name)
    # and renaming them (a surface break for a wording fault); `provision_caches` prices this
    # machine, from the same closure.
    provision_lanes: list[str] = Field(
        default_factory=list,
        description="The instance's own answer (registry 0.32): the lanes it would fetch or "
        "build to hold this one, itself included, less what it already holds. Nothing about "
        "this machine; `provision_caches` prices that. Empty when the instance holds it or "
        "states none, and also where it could not read the lane: read `remote` first.",
    )
    provision_mb: int | None = Field(
        default=None,
        description="What provisioning this lane would cost the instance, in MB: `approx_mb` "
        "summed over `provision_lanes`, so `0` where the instance holds it, whatever this "
        "machine holds, and `0` too where `remote` is `unreadable`, which is no free pull. "
        "Null when not stated, which is not free.",
    )
    local_release: str | None = Field(
        default=None,
        description="The release this machine's copy names in its own `release.json`, read by "
        "the enricher's `lane_status`. Null when that reading finds no snapshot here (absent, "
        "occupied, or unreadable, which `local` can still read as held) or the snapshot names "
        "none (`local_release_unreadable` tells a corrupt file apart).",
    )
    local_release_unreadable: bool | None = Field(
        default=None,
        description="True when this machine's `release.json` exists and does not parse: the "
        "snapshot is still usable, only its provenance is not. Null when the enricher's "
        "`lane_status` finds no snapshot here.",
    )
    remote_release: str | None = Field(
        default=None,
        description="The release the instance's copy names, as it reports it (registry 0.33). "
        "Null when not asked, not held there, or naming none.",
    )
    remote_release_unreadable: bool | None = Field(
        default=None,
        description="True when the instance's `release.json` is present and unparseable. Null "
        "when the instance was not asked or does not report the lane `present`: it works the "
        "flag out for a present lane only.",
    )
    release_labels_match: bool | None = Field(
        default=None,
        description="Whether both copies name the same release: true or false only when both "
        "name one, null otherwise, never true by default. A label names a release, never the "
        "bytes: a stale copy under a newer `release.json` reads the newer label, and "
        "`verify_caches` checks the files here.",
    )
    remote_licence: list[dict[str, Any]] | None = Field(
        default=None,
        description="The terms each source of the lane is read under at the instance "
        "(registry 0.44): `source`, `license`, `license_url`, `attribution`, `notice` and the "
        "use axes, as the enricher states them. `[]` has its reason in "
        "`remote_licence_reason`; **null means not reported** (an older server, or not asked).",
    )
    remote_licence_reason: str | None = Field(
        default=None, description="Why `remote_licence` is empty, in the instance's words."
    )
    remote_table_terms: dict[str, dict[str, Any]] | None = Field(
        default=None,
        description="Tables of the lane under terms of their own at the instance, by table "
        "(registry 0.45): the `cpic` lane's curation tables are CC0 beside allele definitions "
        "that refuse a sale. A table not named is under `remote_licence`. **Null means not "
        "reported** (an older server, or not asked).",
    )


class CacheReport(BaseModel):
    """What this machine can answer by itself, and what a registry would answer for it.

    The question a thin client has to be able to ask before anything else: *which of
    these tools will work here?* Reads both sides and compares them, because a lane
    neither holds is the one case where no route exists and the honest answer is to say
    so rather than to fetch.
    """

    snapshot_route: str = Field(
        description="`JMC_SNAPSHOT_ROUTE` as configured: `auto` (per lane), `local` "
        "(never route out) or `registry` (route out even where a lane exists)."
    )
    target: str = Field(description="Which instance was asked.")
    lanes: list[LaneStatus] = Field(
        default_factory=list, description="Every lane, in the producer's registry order."
    )
    local_count: int = Field(
        description="How many lanes this machine holds. Zero is a real answer: an "
        "unprovisioned box holds none, and `registry_caches` is how you find that out."
    )
    remote_count: int | None = Field(
        default=None,
        description="How many the instance holds (`present` or `stale`), or **null if it "
        "was not asked** — "
        "which is not zero. Null whenever the instance could not be reached, or when "
        "`JMC_OFFLINE` is set, since asking an instance is egress.",
    )
    unreachable: list[str] = Field(
        default_factory=list,
        description="Lanes NEITHER side holds. These are the answers no route can "
        "produce from a snapshot: a tool needing one of them fetches live or reports "
        "that the question was not put.",
    )
    release_differs: list[str] | None = Field(
        default=None,
        description="Lanes held on both sides whose copies name different releases "
        "(`release_labels_match` false): a lookup can answer differently depending on which "
        "side serves it. A lane with no release named on either side is not listed. **Null "
        "when the instance was not asked**, which is not 'nothing differs'.",
    )
    proxy_live_legs: list[dict] | None = Field(
        default=None,
        description="The caching proxy's operator-gated live legs and whether each is open on "
        "the instance (registry 0.32): `upstream`, `open`, `setting`, `passes`, `hint_flags`, "
        "and `closed_because` (registry 0.43), the instance's sentence for a closed leg: the "
        "operator's switch is off, or it is on and the server lacks the client the leg needs. "
        "Decide on `open`. An instance before 0.43 sends no `closed_because` and could report a "
        "leg open whose passes then failed (S46). Null when not asked or the instance predates "
        "the field, never 'every leg open'.",
    )
    note: str = Field(description="What to do with this, in one or two sentences.")


class LaneLookup(BaseModel):
    """One registry snapshot lane, read by key (registry 0.30). Tables, or rows, never both."""

    target: str = Field(description="Which instance answered.")
    registry: str = Field(description="The instance, named with its URL.")
    lane: str
    table: str | None = None
    served_from: str | None = Field(
        default=None,
        description="`local` (the deployment's own snapshot) or `remote:<repo>`; null if unsaid.",
    )
    tables: list[dict] | None = Field(
        default=None, description="Without `table`: each table and the key columns it answers by."
    )
    rows: list[dict] | None = Field(default=None, description="With `table`: the matching rows.")
    truncated: bool | None = Field(
        default=None, description="With `table`: more rows matched than one request returns."
    )
    licence: str | None = Field(
        default=None,
        description=(
            "The terms that restrict a declared use of the lane, as `terms_from` states them "
            "(SPDX). **Null does not mean the source has no licence**: a lane whose licence "
            "refuses no use reads null too, attribution still owed (MITOMAP is CC BY), and so "
            "does one nobody stated. The source's own row in `licensing.csv` has its licence."
        ),
    )
    licence_notice: str | None = Field(
        default=None, description="The terms' own notice: use limits, attribution duties."
    )
    licence_url: str | None = None
    source_licences: list[dict[str, Any]] | None = Field(
        default=None,
        description="Each source's own licence the lane is read under (registry 0.44): "
        "`source`, `license`, `license_url`, `attribution`, `notice` and the use axes, as the "
        "enricher states them; a derived lane lists every source it joins. This, not `licence`, "
        "is what a `licensing.csv` row cites. `[]` has its reason in `source_licences_reason`; "
        "**null means not reported** (an older registry).",
    )
    source_licences_reason: str | None = Field(
        default=None, description="Why `source_licences` is empty, in the registry's words."
    )
    redistribution: str | None = Field(
        default=None,
        description=(
            "Why the lane's snapshot is not published, as upstream records it (`refused: …` or "
            "`unestablished: …`). Rows served from such a lane carry that question with them."
        ),
    )
    terms_from: str | None = Field(
        default=None,
        description="Who stated the licence fields: `registry` (since registry 0.32 the answer "
        "carries the lane's terms), or the installed enricher's catalogue for an older registry.",
    )
    release: str | None = Field(
        default=None,
        description="Which release of the lane answered, as the registry labels it (0.33; null "
        "from an older registry). A label names a release, never the bytes: a stale copy can "
        "carry a newer label (RM445).",
    )
    release_unreadable: bool | None = Field(
        default=None,
        description="`true`: the lane's release record could not be read, so `release` is "
        "null for that reason and the rows were still served. Null from an older registry.",
    )
    revision: str | None = Field(
        default=None,
        description="For a remote read (`served_from: remote:<repo>`), the hub commit every "
        "file of this answer was read at. Null for the deployment's own copy, which keeps none.",
    )
    compares: dict[str, str] | None = Field(
        default=None,
        description="With `table`: per key column, how it was compared with the cells, in "
        "words (`exactly`, or the lane's own fold). Read it to tell a short answer from an "
        "absent one. Null from a registry older than 0.35.",
    )


class DerivedTreeReport(BaseModel):
    """A derived tree built by a registry and installed here, and what it would displace.

    **The capture is the part that matters.** Re-deriving a sidecar means replacing one,
    and a replaced `resolution.csv` can take a hand-curated `source="manual"` row with
    it. So the local files are copied out and the copy is **read back and hashed**
    before anything is written, and a row the incoming tree does not carry is a
    **decision** put in front of you rather than an edit applied behind you.
    """

    spec_dir: str = Field(description="The spec directory.")
    target: str = Field(description="Which instance built the tree.")
    installed: list[str] = Field(
        default_factory=list, description="Sidecars written into the spec directory."
    )
    capture_dir: str | None = Field(
        default=None,
        description="Where the previous bytes were copied, verified by re-reading and "
        "hashing the copy. Null when nothing was displaced. **Never inside the spec "
        "directory** — a name absent from the registry's recognised set is dropped by "
        "the next server-side rebuild.",
    )
    decisions: list[str] = Field(
        default_factory=list,
        description="Rows present locally and absent from the incoming tree, one line "
        'each. **Not applied.** A `source="manual"` row here is hand curation the '
        "remote derivation did not reproduce, and only you know whether that is the "
        "archive catching up or the tree being short.",
    )
    dry_run: bool = Field(description="True when nothing was written.")
    validation_errors: list[str] = Field(
        default_factory=list,
        description="What the instance found wrong with the spec. A broken spec is a "
        "refusal here rather than an empty archive: this route's contract is to "
        "produce, unlike `registry_validate`, whose contract is to report.",
    )
    not_produced: list[str] | None = Field(
        default=None,
        description="Derived names the run did not produce, from its own report. "
        '**"Not produced here", never "this module has none"** — a pass whose '
        "credential the deployment lacks writes nothing and says nothing, so an entry "
        "may be a question about the server rather than about your module; "
        "`registry_caches` answers the snapshot half. **Null means the archive carried "
        "no report**, which is a question that could not be put rather than a clean run.",
    )
    passes_report: list[dict] | None = Field(
        default=None,
        description=(
            "With `passes`: the run's own entry per requested pass (registry 0.30), each "
            "`{command, status, detail, tables}` as sent. A `skipped` status with its `detail` "
            "is the answer to why a table is in `not_produced`. Null when the archive carried "
            "none: an older server, or none asked."
        ),
    )
    notes: list[str] = Field(default_factory=list, description="What the run reported.")
    species_link: SpeciesLinkAnswer | None = Field(
        default=None,
        description="Registry 0.44 (enricher RM683): what the run asked of an animal module's "
        "own species at Ensembl. Null for a human module, or an older server.",
    )
    withheld_rsids: dict[str, list[str]] | None = Field(
        default=None,
        description="Registry 0.46, an animal module: rsIDs Ensembl gave no usable position, by "
        "reason. `ref_unreadable` and `unanchored` are worth a re-run; the others are answers. "
        "Null: an older server did not say.",
    )
    partially_withheld_rsids: dict[str, list[str]] | None = Field(
        default=None,
        description="The same for rsIDs that did get a position while another was left out, so "
        "read it even when nothing is unresolved.",
    )
    next_step: str = Field(description="What to do now.")


class DraftTableCounts(BaseModel):
    """One table's counts from a registry draft, as the registry's report states them."""

    csv: str
    added: int = 0
    already_present: int = 0
    repeated_in_batch: int | None = Field(
        default=None,
        description="Rows this same draft repeated under a key it had just written (registry "
        "0.42, format 0.13), dropped without comparing their cells. Null from an older "
        "instance, which counted them in `already_present`.",
    )
    differs: int = 0
    appended_unkeyed: int = 0
    invalid: int = 0
    other: dict[str, int] = Field(
        default_factory=dict,
        description="Rows under a status this plugin's registry client does not know yet, by "
        "upstream's own name: counted, never dropped.",
    )


class DraftArchiveReport(BaseModel):
    """Rows drafted by a registry that holds the snapshot, and what still needs deciding.

    **Four sources here have no local tool at all** — this plugin wraps ClinVar, CPIC and
    ClinPGx, and the route serves PubMind, CIViC, MITOMAP-miss and STRchive besides. So
    it is a capability a thin client gains rather than only a route it takes.
    """

    spec_dir: str = Field(description="Where the rows were written, or would be.")
    source: str = Field(description="Which drafter ran.")
    target: str = Field(description="Which instance ran it.")
    added: int | None = Field(
        description="Rows appended, summed over `tables`. Null when the archive's report "
        "carried no per-table counts: not counted, never zero."
    )
    already_present: int | None = Field(
        description="Rows whose key a row the spec carried already took; a repeat is dropped "
        "without comparing its cells. From registry 0.42 a repeat within this same draft is "
        "counted apart, as each table's `repeated_in_batch`; an older instance counted both "
        "here. Null as for `added`."
    )
    differs: int | None = Field(
        description="Rows where the source disagrees with something you authored, **left "
        "unchanged** — only you know which side is right, and a source that lags the edge "
        "is the reason this is not a defect report. Null as for `added`."
    )
    tables: list[DraftTableCounts] = Field(
        default_factory=list, description="The registry's counts, table by table."
    )
    warnings: list[str] = Field(
        default_factory=list,
        description="The drafter's own warnings, verbatim, then the registry's normalisation "
        "warnings. Why a draft is short is said here (rows withheld as unplaced, a licence "
        "that restricts use).",
    )
    withheld: dict[str, int | None] | None = Field(
        default=None,
        description="Rows the drafter found and would not write, by its own reason, as the "
        "registry sent them. A reason counted null could not be measured; `{}` means nothing "
        "was withheld; null means not counted (a drafter that keeps no such account, or an "
        "instance older than registry 0.39). `caid_unresolved` rows can be placed only through "
        "the ClinGen Allele Registry, which the registry does not ask: draft them locally online.",
    )
    withheld_brackets: dict[str, int | None] | None = Field(
        default=None,
        description="MITOMAP's second account, beside `withheld`: rated rows in a bracket the "
        "drafter does not map. Null when the report carried none.",
    )
    unjudged_links: int | None = Field(
        default=None,
        description="ClinVar only: citation links kept although ClinVar does not say what "
        "they support. Null for another drafter or an instance older than registry 0.40.",
    )
    folded_variants: int | None = Field(
        default=None,
        description="CIViC only: evidence items that share a `variants.csv` row with another, "
        "so they are in the table although no row counts them. Null for a drafter that folds "
        "nothing.",
    )
    folded_studies: int | None = Field(
        default=None,
        description="CIViC only: the same for `studies.csv` rows. Null as for `folded_variants`.",
    )
    panel_provenance: dict[str, Any] | None = Field(
        default=None,
        description="ClinVar only: the `panel_provenance:` block the registry's drafter "
        "returned (registry 0.40), as for `draft_from_clinvar`.",
    )
    panel_provenance_status: str | None = Field(
        default=None,
        description="ClinVar only: `written` (into module_spec.yaml, read back, logged), "
        "`unchanged`, `withheld: <why>` (an authored significance that differs is yours to "
        "settle), or `preview` on a dry run. Null when the report carried no block.",
    )
    gwas_effects: dict[str, Any] | None = Field(
        default=None,
        description="Registry 0.44, the `gwas` source only: what its effects pass did "
        "(`dataset`, `rows`, `without_association`, `error`, `drawn`). `rows: null` is the "
        "pass not having run, never zero rows. Null for any other source.",
    )
    lanes_read: list[str] = Field(
        default_factory=list, description="The snapshot lanes the registry drafted from."
    )
    skipped: bool | None = Field(
        default=None,
        description="True when the drafter declined to run (a declared-use refusal); null "
        "when the report did not say.",
    )
    needs_curation: list[str] = Field(
        default_factory=list,
        description="Tables that actually hold a placeholder. **Read off the bytes, not "
        "off what the drafter could write** — a real ClinVar draft fills `studies.csv` "
        "completely, so naming it here would send you to fill cells already done. On a "
        "dry run an empty list means *nothing was written*, not *nothing is owed*.",
    )
    installed: list[str] = Field(
        default_factory=list, description="Files written into the spec directory."
    )
    dry_run: bool = Field(description="True when nothing was written.")
    lane: str | None = Field(
        default=None,
        description="The snapshot lane the deployment was missing, when that is why this "
        "failed. Distinct from the tier being absent entirely: both are un-retryable and "
        "only one is fixed by provisioning.",
    )
    next_step: str = Field(description="What to do now.")


# --------------------------------------------------------------------------- #
# Provisioning the snapshot lanes on this machine  (RM30, the local half)
# --------------------------------------------------------------------------- #
class LaneVerification(BaseModel):
    """One lane's bytes against its record, as upstream's `verify_lane` answered (0.12)."""

    lane: str = Field(description="The lane's name, as `caches.CACHE_LANES` declares it.")
    state: str = Field(
        description="`checked`: its files were compared, and `answers` counts the verdicts. "
        "`absent`: this machine holds no snapshot of it, so nothing was compared (never a "
        "pass). `not_checked`: it could not be asked, and `reason` says why."
    )
    lane_state: str | None = Field(
        default=None,
        description="Upstream's `cache status` word for the place it looked (`present`, "
        "`absent`, `occupied`, `stale`, ...). `occupied` or `stale` is checked where it looked: "
        "something is there that no pass will read. Null when it could not be inspected.",
    )
    directory: str | None = Field(
        default=None,
        description="Where upstream looked: the directory `cache status` reads, `.env` "
        "included, which is the one the passes read for a held lane. Null when the lookup "
        "itself failed.",
    )
    env_var: str | None = Field(
        default=None, description="The lane's variable, which pins `directory` for a CLI run."
    )
    answers: dict[str, int] = Field(
        default_factory=dict,
        description="Files by upstream's verdict (`download.VERIFY_ANSWERS`), every verdict "
        "listed, zero included. Only `equal` is a file shown intact; `cannot_say` is never "
        "clean.",
    )
    problems: list[str] = Field(
        default_factory=list,
        description="Each `differs` or `missing` file with upstream's reason, at most 20; "
        "`answers` has the count.",
    )
    cannot_say: dict[str, int] = Field(
        default_factory=dict, description="Why a file could not be compared, with a count."
    )
    reason: str | None = Field(default=None, description="Why a lane is `absent` or `not_checked`.")


class CacheVerification(BaseModel):
    """This machine's snapshot lanes checked against their manifest or published release."""

    lanes: list[LaneVerification] = Field(description="One per lane asked, in registry order.")
    totals: dict[str, int] = Field(
        description="Files by verdict across the `checked` lanes; an absent lane adds nothing."
    )
    intact: bool | None = Field(
        description="True: every lane asked was checked and every file is `equal`. False: a "
        "file `differs` or is `missing`. Null otherwise: a lane absent or not checked, or a "
        "file upstream `cannot_say` about. Null is not a pass."
    )
    next_step: str


class CachePlanLane(BaseModel):
    """One lane priced: where it stands, how it would arrive, and what it would cost."""

    lane: str = Field(description="The lane's name, as `caches.CACHE_LANES` declares it.")
    serves: str | None = Field(
        default=None, description="What having it gets you, in the producer's own words."
    )
    state: str | None = Field(
        default=None,
        description="The installed enricher's own state for the lane (`caches.LANE_STATES`): "
        "`present`, `stale` (held but out of date; `stale_reason` says why, and it is "
        "offered again like an absent lane), `absent`, or `occupied` (a directory that "
        "exists and holds no snapshot, which provisioning refuses to build over rather "
        "than deleting), or `unreadable` (0.11: inspecting the directory failed, so the "
        "enricher withholds the verdict; `unreadable_reason` carries the path and the OS "
        "error; it is not offered until that is repaired). Null when the installed "
        "enricher cannot be asked.",
    )
    stale_reason: str | None = Field(
        default=None,
        description="Why the enricher reads a held lane as out of date, in its own words, "
        "when the state is `stale`.",
    )
    route: str = Field(
        description="How it would arrive: `present` (nothing to do), `pull` (a download: a "
        "published snapshot, or for a per-host lane such as `ipd_imgt_hla` the curators' own "
        "release, fetched directly), `build` (nothing publishes it, so building here is the "
        "only route there will ever be), or `none`.",
    )
    why_no_route: str | None = Field(
        default=None,
        description="The producer's own sentence for why neither route exists — Ensembl "
        "is built by just-dna-pipelines, not here.",
    )
    named_only: str | None = Field(
        default=None,
        description="Why this lane is built only when named, in the producer's words, or null. "
        "Such a lane is never in an offer; `provision_caches(dry_run=false, lanes=[...])` builds "
        "it when you name it.",
    )
    caution: str | None = Field(
        default=None,
        description="What this lane cannot do here, in the producer's own words, even though "
        "it has a route — Ensembl can be pulled but is built by just-dna-pipelines rather "
        "than here, and AlphaGenome's input is behind a sign-in the operator accepts "
        "themselves. Read it before offering the lane to anybody.",
    )
    licence_skip: str | None = Field(
        default=None,
        description="Why the terms stop this fetch under the `declared_use` you passed. "
        "A source that forbids sale is skipped on an `unstated` declaration rather than "
        "assumed: the tool may not assert a purpose on your behalf.",
    )
    estimate_mb: float | None = Field(
        default=None,
        description="Estimated size: the lane's own `approx_mb`, in whole megabytes. Null "
        "means the lane declares none, which is not the same as small.",
    )
    estimate_basis: str | None = Field(
        default=None,
        description="Where the estimate came from (the lane's own declaration).",
    )
    measured_mb: float | None = Field(
        default=None,
        description="What the lane actually occupies, when it is already here. Better data "
        "than the estimate for a lane you hold, and reported beside it rather than instead.",
    )
    parents_absent: list[str] = Field(
        default_factory=list,
        description="Lanes this one is derived from that are not here yet. A derived lane's "
        "real price is dominated by these: `mitomap_miss` is 0.06 MB built and pins ClinVar, "
        "which is 270 MB to pull.",
    )
    parents_mb: float | None = Field(
        default=None, description="What those absent parents would cost, summed."
    )
    total_mb: float | None = Field(
        default=None, description="Its own estimate plus its absent parents'."
    )
    fits: bool | None = Field(
        default=None,
        description="Whether the volume holding the caches has room, with headroom. "
        "**Null is not false**: a lane nobody could price, a disk nobody could read and a "
        "cache location that cannot be written (`offer_withheld` says why) all give null, "
        "and none is a lane that failed to fit.",
    )
    build_command: str | None = Field(
        default=None,
        description="How to build it by hand, as typed. Not derivable from the lane name.",
    )
    env_var: str | None = Field(
        default=None, description="The variable that moves this lane's location."
    )
    release: str | None = Field(default=None, description="Which snapshot is here, when one is.")
    occupied_path: str | None = Field(
        default=None,
        description="The directory to move aside, when the state is `occupied`.",
    )
    unreadable_reason: str | None = Field(
        default=None,
        description="Why the enricher could not inspect the lane (the path and the OS error), "
        "when the state is `unreadable`. A disk or permission fault to repair before any pull.",
    )


class CachePlan(BaseModel):
    """What provisioning the snapshot caches here would cost, and whether to ask at all.

    Read-only unless you asked it to build. The offer it describes has two sizes: the
    lanes nothing publishes — which a registry proxy cannot serve either, so they are the
    ones worth building before a session — and the whole provisionable surface, for a box
    with room. **An offer is withheld rather than shrunk** when the cost cannot be stated.
    """

    cache_dir: str | None = Field(
        default=None,
        description="Where the lanes go, taken from each lane's own resolver rather than "
        "rebuilt from the variable — the subdirectories are not the lane names "
        "(`constraint` lives in `gnomad_constraint`).",
    )
    cache_dir_configured: bool = Field(
        default=False,
        description="Whether somebody chose this location deliberately. **False blocks "
        "nothing** — unset means the place the resolvers already use, and the small offer "
        "fits there. Mention moving it before a multi-gigabyte pull, never as a step to do "
        "first: nobody configures an environment as their opening move.",
    )
    cache_dir_usable: bool | None = Field(
        default=None,
        description="Whether that location can actually be written — the directory exists "
        "and is writable, or the nearest ancestor that exists is, so a first run creates "
        "it. **False is what withholds the offer**, and it names what is in the way: a "
        "non-directory at that exact path (some boxes keep a read-only file there on "
        "purpose, so an unconfigured run raises instead of filling the root filesystem) or "
        "an ancestor nobody may write to. Null means unanswerable.",
    )
    cache_dir_var: str | None = Field(
        default=None, description="The variable to set, named so it need not be remembered."
    )
    free_mb: float | None = Field(
        default=None,
        description="Free space on the volume that would hold the caches, measured at the "
        "nearest existing ancestor. Null rather than a number from the wrong volume.",
    )
    lanes: list[CachePlanLane] = Field(
        default_factory=list, description="Every lane, in the registry's own order."
    )
    prewarm_lanes: list[str] = Field(
        default_factory=list,
        description="The offer worth making first: absent lanes that nothing publishes, so "
        "building here is the only route — and the lanes a registry proxy cannot serve "
        "either. Cheap, and each carries its own recorded reason upstream.",
    )
    prewarm_mb: float = Field(
        default=0.0, description="What that set costs in total, parents counted once."
    )
    prewarm_build_mb: float = Field(
        default=0.0,
        description="The disk the built lanes occupy — around 15 MB for all five, which is "
        "why the offer is worth making. **Not a claim that nothing is downloaded**: four of "
        "the five fetch their own inputs, they just do not keep them.",
    )
    prewarm_pull_mb: float = Field(
        default=0.0,
        description="The part that is still a download: the parents a derived lane pins. "
        "`mitomap_miss` is 0.06 MB built and pins ClinVar at 270 MB, so **state this number "
        "separately** — an author who said yes to 13 MB did not say yes to a quarter of a "
        "gigabyte. Zero when the parents are already here, which is the common case.",
    )
    full_lanes: list[str] = Field(
        default_factory=list,
        description="Every absent lane that could be provisioned at all and fits, pulls "
        "included. The second-run offer, for a box with room.",
    )
    full_mb: float = Field(
        default=0.0, description="What the whole surface costs, parents counted once."
    )
    unavailable: list[str] = Field(
        default_factory=list,
        description="Lanes no offer may name, each with the producer's reason — no route, "
        "terms that stop the fetch, or an artifact so large that taking it is the operator's "
        "own deliberate act rather than a yes at a prompt. Say these out loud rather than "
        "silently omitting them: a lane absent from an offer with no reason reads as an "
        "oversight. Provisioned only when a caller names the lane.",
    )
    too_large: list[str] = Field(
        default_factory=list,
        description="Lanes this disk cannot hold, with both numbers. **Never offer one** — "
        "and never hide it either, because the answer is a bigger volume, not a smaller ask.",
    )
    provisioned: list[str] = Field(
        default_factory=list,
        description="One line per lane actually attempted, carrying upstream's own verdict "
        "verbatim. Empty on a plan.",
    )
    prewarm_answered: bool | None = Field(
        default=None,
        description="Whether the small offer has been answered — null is *not asked yet*, "
        "false is *asked and declined*, and the difference is the whole point: an offer "
        "already refused is never raised again.",
    )
    full_answered: bool | None = Field(
        default=None, description="The same, for the whole-surface offer."
    )
    offer: str | None = Field(
        default=None,
        description="Which offer is open right now — `prewarm`, `full`, or null for *say "
        "nothing*. Null covers every quiet case: already answered, already provisioned, "
        "nothing that fits, or the small set declined, after which the big one is never "
        "raised. **Ask only when this names an offer, and ask once.**",
    )
    record_with: list[str] = Field(
        default_factory=list,
        description="`NAME=value` pairs that record an answer, whichever way it goes — save "
        "the one that matches what the author said with `remember_setting`, never into a file "
        "yourself. Recording "
        "a refusal matters more than recording a yes: it is what stops the next session "
        "asking again.",
    )
    offer_withheld: str | None = Field(
        default=None,
        description="Why no offer should be made at all — the cache directory is unset, or "
        "free space could not be read. An offer that cannot state its cost is not an offer.",
    )
    note: str = Field(description="What this measured and what it is estimating.")


class NearbyGeneOut(BaseModel):
    """One MANE gene within the 512 kb horizon of a position."""

    gene: str
    start: int = Field(description="GRCh38, 1-based, as MANE places the gene.")
    end: int
    distance_bp: int = Field(
        description="0 when the position is inside the gene; otherwise bases to its nearer end."
    )


class GeneHintOut(BaseModel):
    """Genes within reach of one position whose rows name none (F105, F147); one field set."""

    variant_keys: list[str] = Field(description="Every row key placed at this position.")
    chrom: str
    position: int
    genes: list[NearbyGeneOut] | None = Field(
        default=None,
        description=(
            "In upstream's order, by start then name. The distance is a fact to read, not a "
            "ranking: the Atlas attributes the gene, and a nearer one is not likelier."
        ),
    )
    reason: str | None = Field(
        default=None,
        description=(
            "Why there are none: `no_snapshot` (the MANE lane is not provisioned, so nobody "
            "asked), `no_gene_within_horizon`, or a build MANE does not place."
        ),
    )


class ExpressionReport(BaseModel):
    """Outcome of the AlphaGenome Atlas pass — predicted per-gene expression effects.

    One row per `(variant, gene)` pair in `expression_effects.csv`, machine-produced
    and never authored. **Nothing here is a clinical claim**: `effect_direction` is
    the sign of a predicted expression change, and whether raising a gene is good,
    bad or neither is a judgement this pass does not make and cannot make for you.
    """

    success: bool = Field(description="Whether the pass completed.")
    spec_dir: str = Field(description="The spec directory.")
    gene: str | None = Field(default=None, description="The HGNC symbol the query filtered on.")
    interval: str | None = Field(
        default=None, description="The interval queried, as `chrom:start-end`, 1-based."
    )
    dataset: str | None = Field(
        default=None,
        description="The Atlas release the rows came from, e.g. `alphagenome_atlas_2026-09-11`.",
    )
    candidates: int | None = Field(
        default=None,
        description=(
            "Variants the service returned a scored block for. **`null` means nothing counted "
            "them**, never zero — the pass raised before reporting."
        ),
    )
    written: int | None = Field(
        default=None, description="Rows this run wrote. `null` on a failure, never zero."
    )
    rows: int | None = Field(
        default=None,
        description=(
            "Rows in `expression_effects.csv` after the merge, existing ones included. The "
            "sidecar is merge-not-clobber, so this exceeds `written` on a second run."
        ),
    )
    withheld: dict[str, int] = Field(
        default_factory=dict,
        description=(
            "Candidates not written, by upstream's own named reason. Every candidate is either "
            "written or counted here — a candidate that is neither is a bug, not a silence."
        ),
    )
    accounts_for_every_candidate: bool | None = Field(
        default=None,
        description=(
            "Whether `candidates == written + sum(withheld)`. `null` when the pass did not get "
            "far enough to say, which is not the same as False."
        ),
    )
    dry_run: bool = Field(
        default=False, description="True when nothing was asked or written: a plan, with its cost."
    )
    estimated_snvs: int | None = Field(
        default=None,
        description="On an interval dry run: single-base changes the query would score. Else null.",
    )
    estimated_minutes: float | None = Field(
        default=None,
        description="On an interval dry run: minutes at upstream's measured rate. Not a bound.",
    )
    licence_note: str | None = Field(
        default=None,
        description=(
            "What running this did to the module's licence position. AlphaGenome **Atlas** output "
            "is non-commercial-only and lands `alphagenome_atlas` in licensing.csv with "
            "`commercial_use=false`, which binds the whole artifact. This is a different source "
            "from `alphagenome_avi`, whose terms are permissive."
        ),
    )
    windows: int | None = Field(
        default=None,
        description="With `rows=true`: windows planned from the module's own rows. Null otherwise.",
    )
    windows_run: int | None = Field(
        default=None,
        description=(
            "With `rows=true`: windows actually queried. Below `windows` when a window failed and "
            "the run stopped there; zero on a dry run."
        ),
    )
    seconds_elapsed: float | None = Field(
        default=None,
        description=(
            "With `rows=true`: wall-clock seconds the windows took, measured. Null on a dry run "
            "or when no window was asked."
        ),
    )
    slowest_window_seconds: float | None = Field(
        default=None,
        description=(
            "With `rows=true`: the slowest single window, measured. The plan's ~2 s a window is "
            "a best case; one window has taken minutes."
        ),
    )
    row_status: dict[str, int] | None = Field(
        default=None,
        description=(
            "With `rows=true`: one status per variants.csv row after the run, as "
            "`top_expression_effects(module_rows_only=true)` reports it. Null otherwise."
        ),
    )
    row_examples: dict[str, list[str]] = Field(
        default_factory=dict,
        description="Up to ten variant keys per non-`scored` status.",
    )
    no_gene_candidates: list[GeneHintOut] = Field(
        default_factory=list,
        description=(
            "With `rows=true`: one entry per position whose rows name no gene, with the MANE "
            "genes whose 512 kb horizon covers it. Query hints, not the rows' gene: often "
            "dozens, each a separate Atlas query. Never written into variants.csv."
        ),
    )
    warnings: list[str] = Field(default_factory=list, description="Upstream's own warnings.")
    next_step: str | None = Field(default=None, description="What to do with the rows.")


class RankedExpressionEffect(BaseModel):
    """One `(variant, gene)` prediction, with the two numbers that decide whether to read it."""

    chrom: str | None = None
    start: int | None = None
    ref: str | None = None
    alt: str | None = None
    rsid: str | None = Field(
        default=None,
        description=(
            "Null is the COMMON case and not a defect: the Atlas answers by coordinate and names "
            "no rsID. A null here does not mean the variant is undescribed — check with "
            "`lookup_variant` before calling it novel."
        ),
    )
    gene: str = Field(description="The gene AlphaGenome attributed the effect to, its symbol.")
    effect_size: float | None = Field(
        default=None,
        description=(
            "The single strongest tissue track's value, its sign kept; `effect_direction` is the "
            "majority sign across tracks, so the two can point opposite ways, and that is the "
            "enricher's meaning, not a broken row."
        ),
    )
    effect_direction: str | None = Field(
        default=None,
        description=(
            "increase | decrease | null. An EXPRESSION direction, never a clinical one — raising "
            "a gene may be good, bad or neither. `null` where no track agreed on a sign, which is "
            "an honest unknown rather than a missing value."
        ),
    )
    tracks_agreeing: int | None = None
    tracks_total: int | None = None
    consensus: float | None = Field(
        default=None, description="`tracks_agreeing / tracks_total`, computed here for sorting."
    )
    distance_to_gene: int | None = Field(
        default=None,
        description=(
            "Bases from the gene's MANE span; 0 means inside it. **`null` means the MANE lane was "
            "absent**, not that the variant sits on the gene."
        ),
    )


class ExpressionRanking(BaseModel):
    """The strongest predictions in `expression_effects.csv`, so 24,000 rows are readable.

    A reader, not a pass: it writes nothing and asks no source. It exists because the
    sidecar is sized by the interval queried rather than by the module, and an author
    deciding which variants are worth authoring cannot page through it by hand.
    """

    spec_dir: str
    total_rows: int = Field(description="Rows in the sidecar before any filter.")
    genes: list[str] = Field(default_factory=list, description="Every gene present, sorted.")
    matched: int = Field(description="Rows passing the filters, before `limit` truncated them.")
    returned: int = Field(description="Rows actually in `effects`.")
    direction_unknown: int = Field(
        default=0,
        description=(
            "Rows whose `effect_direction` is null — no track agreed on a sign. Counted rather "
            "than dropped: a prediction with no direction is a real answer about the variant."
        ),
    )
    direction_counts: dict[str, int] = Field(
        default_factory=dict,
        description=(
            "`effect_direction` over every matched row, not just the returned ones, with null "
            "counted as `unknown`. The track-majority sign: count this column, not the sign of "
            "`effect_size`, which disagrees with it on some rows."
        ),
    )
    row_status: dict[str, int] | None = Field(
        default=None,
        description=(
            "With `module_rows_only`: one status per variants.csv row, summing to the rows read. "
            "`scored` — a prediction for the row's own gene and effect allele; "
            "`gene_not_at_locus` — the sidecar holds other genes there only, which is not a "
            "fact about the model: the row's gene may never have been asked (an interval query "
            "names one gene; rows=true asks it); `allele_not_scored` — the row's own gene is there "
            "for other alleles only, as for any indel, since a window query returns single-base "
            "changes; `not_scored` — nothing at that position (not "
            "queried, or withheld); `reference_only` — the genotype "
            "has no non-reference allele to score; `no_reference` — placed, but no reference "
            "allele is known, so the effect allele is unknown; `no_gene` / `unresolved` — no "
            "gene or no coordinate to ask with; `unreadable` — rows variants.csv validation "
            "refused, with the errors in `row_examples`. Null when the filter was not asked for."
        ),
    )
    row_examples: dict[str, list[str]] = Field(
        default_factory=dict,
        description="Up to ten variant keys per non-`scored` status, so a gap can be looked at.",
    )
    effects: list[RankedExpressionEffect] = Field(default_factory=list)
    next_step: str | None = None


# --------------------------------------------------------------------------- #
# The three checks that put a question to a catalogue and record having put it
# --------------------------------------------------------------------------- #
class AcmgVerdictRow(BaseModel):
    """One gene's verdict against the ACMG secondary-findings list.

    Grouped by gene rather than listed per row, because every verdict is a statement
    about a *gene*: a per-row list prints one sentence once per variant in it, which is
    the aggregate-repeated-warnings rule at a different grain.
    """

    gene: str
    rows: list[int] = Field(
        default_factory=list,
        description="1-based `variants.csv` lines carrying this gene, first one first.",
    )
    message: str = Field(description="Upstream's own sentence, verbatim.")


class AcmgReportModel(BaseModel):
    """Whether each authored `acmg_sf` agrees with the ACMG secondary-findings list.

    **Reports, never fills.** `acmg_sf` is an authored cell this asks a registry about,
    so writing it from the list would make the check compare the list against itself —
    §2's one cell, one source rule, and the reason upstream marks the column
    redundancy-bearing.
    """

    spec_dir: str
    version: str | None = Field(
        default=None,
        description="The SF list version consulted (e.g. `3.2`), or **null when no list "
        "was obtained** — in which case nothing was checked and `skipped` says why.",
    )
    checked: int | None = Field(
        default=None,
        description="Rows the question could be asked about (upstream's `checked`: a gene "
        "the list could be read for, blank cells included). **Null means the check did not "
        "run.** How many rows state a value is `stated`.",
    )
    stated: int | None = Field(
        default=None,
        description="Rows that state an `acmg_sf` (true or false). Zero means every cell is "
        "blank, so `clean` compared nothing. Null when no list was read.",
    )
    clean: bool | None = Field(
        default=None,
        description="True when every stated `acmg_sf` agrees. Null when nothing was "
        "checked — a check that could not run is not a check that passed.",
    )
    mismatches: list[AcmgVerdictRow] = Field(
        default_factory=list,
        description="Genes whose authored `acmg_sf` disagrees with the list.",
    )
    unverifiable: list[AcmgVerdictRow] = Field(
        default_factory=list,
        description="Disagreements the list cannot settle — **read these before the "
        "mismatches**. The module may be current against a list that has moved; ACMG "
        "republishes, and conforming a row to a stale list is the archive-lags-the-edge "
        "failure §2 exists to prevent.",
    )
    notes: list[AcmgVerdictRow] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    skipped: str | None = Field(
        default=None,
        description="Why the check did not run, when it did not. Null on a run that ran.",
    )
    attested: bool = Field(
        description="Whether `verification.json` records that the question was put."
    )
    attestation_note: str | None = None
    next_step: str | None = None


class BandDifference(BaseModel):
    """One repeat band this module and STRchive draw in different places."""

    kind: str = Field(description="Upstream's finding kind, verbatim.")
    group_key: str = Field(description="The locus group the band belongs to.")
    locus_id: str | None = None
    value: str | None = Field(default=None, description="What the module states.")
    source_value: str | None = Field(default=None, description="What STRchive states.")
    detail: str | None = None


class RepeatBandReport(BaseModel):
    """A module's `repeat_alleles.csv` bands against STRchive's, and what differs.

    **A difference is never a defect and never fails anything.** Where a catalogue and
    an expert author draw a repeat threshold in different places, both are claims by an
    authority — so this reports and the compile does not care, which is the same stance
    the `clin_sig` and PGx allele-function checks take.
    """

    spec_dir: str
    compared: list[str] = Field(
        default_factory=list,
        description="Locus groups actually compared — **the denominator**. An empty list "
        "beside an empty `findings` means nothing was compared, not that everything agreed.",
    )
    withheld: list[str] = Field(
        default_factory=list,
        description="`group: why` for a group nothing could be compared against. The "
        "sentence is carried because the two reasons send a reader to different places — "
        "the catalogue has never heard of this gene, versus it holds it under another motif.",
    )
    contested: list[str] = Field(
        default_factory=list,
        description="`gene/motif` keys **several catalogue loci claim** — an ambiguity in "
        "STRchive, not a disagreement with this module. Reported, never resolved by "
        "picking one.",
    )
    findings: list[BandDifference] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    mode: str | None = None
    dataset: str | None = Field(default=None, description="Which STRchive release answered.")
    attested: bool = Field(
        description="Whether `verification.json` records that the question was put."
    )
    attestation_note: str | None = None
    next_step: str | None = None


class LocusCoverageRow(BaseModel):
    """What a variant-literature index holds for one locus, and at which tier."""

    rsid: str | None = None
    tier: str | None = Field(
        default=None,
        description="Which tier answered. `unchecked` means the index was not asked or "
        "did not answer — not that it holds nothing.",
    )
    asked_tier: str | None = None
    reason: str | None = None
    allele_pmids: int | None = None
    position_pmids: int | None = None
    position_only_pmids: int | None = Field(
        default=None,
        description="Papers on the position node and on no allele node — the residue "
        "that names an allele the index could not pin to this row.",
    )
    node_id: str | None = None


class UnaskedLocusRow(BaseModel):
    """A locus authored by coordinate alone that no `resolution.csv` placement gave an rsID."""

    locus: str = Field(description="`chrom:start`, as the authored row states it.")
    tables: list[str] = Field(description="The authored tables naming it with no rsID.")
    resolved_rsids: list[str] = Field(
        default_factory=list,
        description="rsIDs `resolution.csv` holds at this coordinate. The pass did not use "
        "them: it asks the rsIDs the authored tables name.",
    )


class LiteratureCoverageReportModel(BaseModel):
    """Which papers a variant-literature index holds for this module's alleles.

    **It answers *which papers discuss an already-identified allele*. It does not answer
    *which allele a name meant*** — those read as the same question and are not. Writes
    no row and no `sources.csv` entry: nothing here reaches a module's tables, so the
    module does not *use* this source. What it writes is the attestation that the
    question was put, over how many loci, and at which tier each was answered.
    """

    spec_dir: str
    total_loci: int = Field(
        description="Loci the pass asked: the distinct rsIDs the authored tables it read "
        "name, plus those `resolution.csv` gives coordinate rows. A coordinate it places "
        "nowhere is not among them; see `not_asked`."
    )
    answered: int = Field(
        description="Loci the index gave an answer about — the denominator any coverage "
        "number is out of. `total_loci - answered` were never established either way."
    )
    offline: bool = Field(
        description="True when every locus was recorded as unchecked because no request "
        "was made. A coverage number from an offline run measures nothing."
    )
    tiers: dict[str, int] = Field(
        default_factory=dict, description="How many loci each tier answered, tier → count."
    )
    position_only_residue: int = Field(
        default=0,
        description="Papers across every locus sitting on a position node and no allele "
        "node. A high residue means the index knows the site and not the allele.",
    )
    degraded: list[str] = Field(
        default_factory=list,
        description="Loci answered at a weaker tier than the one asked for.",
    )
    tables_read: list[str] = Field(default_factory=list)
    tables_not_read: dict[str, str] = Field(
        default_factory=dict, description="Table → why it was not read."
    )
    not_asked: list[UnaskedLocusRow] = Field(
        default_factory=list,
        description="Loci the module authors by coordinate with no rsID, in the tables read, "
        "that no matching `resolution.csv` placement gave an rsID. The pass is keyed on "
        "rsIDs, so these were never asked and are in no count above, nor in the record's "
        "`subjects`.",
    )
    loci: list[LocusCoverageRow] = Field(
        default_factory=list, description="Per locus; empty unless `detail=true`."
    )
    attested: bool = Field(
        description="Whether `verification.json` records that the question was put."
    )
    attestation_note: str | None = None
    next_step: str | None = None


class FunctionConflictRow(BaseModel):
    """An authored `function_status` that a nomenclature authority does not support."""

    gene: str
    allele: str
    authored: str | None = None
    reported: str | None = None
    source: str = Field(description="Which authority disagreed: `pharmvar` or `cpic`.")
    also: list[str] = Field(
        default_factory=list,
        description="Other authorities stating the same value against this cell: one "
        "disagreement, however many legs repeat it.",
    )


class PgxCheckReport(BaseModel):
    """Authored allele functions against PharmVar and CPIC, and which leg answered.

    **Reports, never fills.** A difference is a decision for a pilot. The legs are not two
    opinions: PharmVar displays CPIC's function for each allele (F281). What is written is
    `licensing.csv` (a row per source consulted, merge-never-clobber) and `verification.json`,
    both by upstream's own pass.
    """

    spec_dir: str
    compared: int = Field(
        description="Authored alleles an authority actually named back — **the "
        "denominator**. Zero beside empty `conflicts` means nothing was compared, not "
        "that everything agreed; `routes`, `skipped` and `skipped_offline` say why."
    )
    conflicts: list[FunctionConflictRow] = Field(default_factory=list)
    routes: dict[str, str] = Field(
        default_factory=dict,
        description="`source -> snapshot | live` for each leg that answered. A leg absent "
        "here did not answer, and one of the two skip lists carries its reason.",
    )
    skipped: list[str] = Field(
        default_factory=list,
        description="Legs the declared `use` did not permit — a licence refusal, cleared "
        "by a declaration and never by egress.",
    )
    skipped_offline: list[str] = Field(
        default_factory=list,
        description="Legs with neither a built snapshot nor a live route under the offline "
        "ceiling. Did not run, which is not ran-and-found-nothing.",
    )
    warnings: list[str] = Field(
        default_factory=list,
        description="Upstream's, verbatim — including the tautology note when a leg reads "
        "the release the module was drafted from and compares each value with itself.",
    )
    licence_rows: int = Field(
        description="Rows now in `licensing.csv` for the sources consulted. A source you "
        "used is a source the module records."
    )
    declared_use: str
    attested: bool = Field(
        description="Whether `verification.json` now carries an `allele_function` record. "
        "Upstream writes it; this reads it back rather than trusting the call."
    )
    next_step: str | None = None


class EvidenceConflictRow(BaseModel):
    """An authored `evidence_level` that ClinPGx's own record does not support."""

    rsid: str | None = None
    drug: str
    genotype: str | None = None
    authored: str
    reported: str


class ClinPgxCheckReport(BaseModel):
    """Authored `pharm_variants.csv` evidence levels against the ClinPGx snapshot.

    **Reports, never fills**, and it is the check that pairs `draft_from_clinpgx`: a
    module drafted from the snapshot this reads is compared against its own source, and
    upstream says so (`not_checked: tautology`) rather than reporting a zero it could
    not have avoided.
    """

    spec_dir: str
    compared: int = Field(
        description="Authored evidence levels actually looked up — the denominator. "
        "Empty `conflicts` says three things on its own, and `not_checked` separates them."
    )
    not_checked: str | None = Field(
        default=None,
        description="Null exactly when the comparison ran. Otherwise why it did not: "
        "`nothing_to_check` (no `pharm_variants.csv`, and no record is minted), "
        "`not_permitted` (the declared `use`), `offline` / `no_reference` (no snapshot), "
        "or `tautology` (drafted from this very release, every value still the drafter's).",
    )
    conflicts: list[EvidenceConflictRow] = Field(default_factory=list)
    unmatched: list[str] = Field(
        default_factory=list,
        description="Authored rows the snapshot holds no record for — unverified, not wrong.",
    )
    dataset: str | None = Field(default=None, description="The snapshot release that answered.")
    declared_use: str
    warnings: list[str] = Field(default_factory=list)
    attested: bool = Field(
        description="Whether `verification.json` now carries a `pgx_evidence_level` record. "
        "A module with no `pharm_variants.csv` gets none, deliberately."
    )
    next_step: str | None = None


class LabelVerdictRow(BaseModel):
    """Where one authored claim landed on upstream's two verdict axes (RM175)."""

    subject: str = Field(description="The claim, as upstream spells it: `CYP2C19*2 + clopidogrel`.")
    tier: str = Field(description="`gene` or `allele`: which question the labels answered.")
    concordance: str = Field(description="Do the labels that reached it agree with each other.")
    position: str = Field(description="Where the module's claim sits relative to them.")
    contested: bool


class LabelDifferenceRow(BaseModel):
    """One established difference about one claim, with upstream's whole sentence."""

    kind: str
    subject: str
    tier: str
    detail: str = Field(
        description="Upstream's sentence: the levels stated and which label said each."
    )


class DrugLabelReport(BaseModel):
    """A PGx module's gene/allele/drug claims against the drug labels regulators publish.

    **Reports, never fills, never fails a compile.** Regulators disagree with each other
    and with a curator; a difference is two authorities drawing a line in different
    places. Writes the `regulator_label_agreement` record and no `licensing.csv` row.
    """

    spec_dir: str
    not_checked: str | None = Field(
        default=None,
        description="Null exactly when the comparison ran. Otherwise why not: "
        "`nothing_to_check` (no PGx table, or no table names a drug beside a gene), "
        "`not_permitted` (the declared `use`), `no_reference` (no snapshot provisioned), "
        "or a could-not-read reason.",
    )
    compared: list[str] = Field(
        default_factory=list,
        description="Claims at least one label reached: **the denominator**. Empty beside "
        "empty `findings` means nothing was compared, not that everything agreed.",
    )
    tier_subjects: dict[str, int] = Field(
        default_factory=dict, description="Claims answered at each join tier."
    )
    findings: list[LabelDifferenceRow] = Field(default_factory=list)
    verdicts: list[LabelVerdictRow] = Field(default_factory=list)
    arm_summary: str | None = Field(
        default=None, description="Upstream's sentence per verdict arm reached, with counts."
    )
    concordance_arms: dict[str, int] = Field(default_factory=dict)
    position_arms: dict[str, int] = Field(default_factory=dict)
    withheld: list[str] = Field(
        default_factory=list,
        description="Claims no label reaches at either tier. Counted, never negated: an "
        "unlabelled pair has not been shown to lack pharmacogenomics.",
    )
    unnamed_alleles: list[str] = Field(
        default_factory=list,
        description="Allele claims no label names whose gene-tier sibling was answered: "
        "covered at the gene tier only.",
    )
    unstated_labels: list[str] = Field(
        default_factory=list,
        description="Label ids reached that state no testing level: unknown, never "
        "`No Clinical PGx`.",
    )
    unknown_levels: list[str] = Field(
        default_factory=list,
        description="Levels the snapshot states that this release does not know.",
    )
    regulators: list[str] = Field(default_factory=list)
    dataset: str | None = Field(default=None, description="The label snapshot that answered.")
    declared_use: str
    mode: str | None = None
    warnings: list[str] = Field(default_factory=list)
    recorded_at: str | None = Field(
        default=None, description="`checked_at` of the record on disk after the call."
    )
    record_unchanged: bool | None = Field(
        default=None,
        description="True when the record after this call equals the one before it, field by "
        "field: usually this call kept it (a skip never displaces an earlier answer while the "
        "authored bytes stand), or it wrote an identical record within the same second "
        "(`checked_at` has one-second resolution). Either way the record describes that "
        "earlier run. Null when there is no record.",
    )
    attested: bool = Field(
        description="Whether `verification.json` now carries a `regulator_label_agreement` "
        "record. A module with no PGx table gets none, deliberately."
    )
    next_step: str | None = None


class ImpactFindingRow(BaseModel):
    """One thing the Atlas said that the local AVI snapshot could not have said."""

    kind: str
    variant: str
    detail: str
    observed_ref: str | None = None


class UnansweredVariant(BaseModel):
    variant: str
    reason: str = Field(
        description="Why there is no answer, as upstream gives it (`absent_from_snapshot`, "
        "`offline`, `no_client`, `not_scored`, a could-not-ask reason, ...). None of them "
        "is a zero. `unplaced` is a row never looked up (no usable `resolution.csv` locus, or "
        "a genotype calling none of the locus's ALTs); `absent_from_snapshot` was looked up."
    )


class VariantImpactReport(BaseModel):
    """A module's variants against AlphaGenome's precomputed impact (AVI) scores (RM175).

    **Reports, never repairs.** The local snapshot decides most rows offline; the Atlas is
    asked only for a variant whose knot interval straddles the `threshold` given.
    """

    spec_dir: str
    subjects: int = Field(
        description="Distinct variant labels the check had an opinion about: **the "
        "denominator** the attestation publishes. An rsID-only row is labelled by its rsID, "
        "and scored at its `resolution.csv` placement (overrides applied) where that names a "
        "usable locus and the row's genotype calls one of the locus's ALTs."
    )
    decided: list[str] = Field(
        default_factory=list,
        description="Variants the local snapshot decided on its own, one entry per scored "
        "allele: a label repeats for a variant scored at two alleles or by two genotype rows.",
    )
    straddling: list[str] = Field(
        default_factory=list,
        description="Variants whose knot spans `threshold`, computed offline before any request.",
    )
    refined: list[str] = Field(
        default_factory=list,
        description="Straddling variants the Atlas answered with a score. Upstream keeps the "
        "label and drops the score (compiler RM658, open), so which side of `threshold` a "
        "refined variant falls on is not known here; a threshold no knot straddles decides it. "
        "The rest of `straddling` are in `unanswered` with their reason.",
    )
    unanswered: list[UnansweredVariant] = Field(default_factory=list)
    unanswered_by_reason: dict[str, int] = Field(default_factory=dict)
    findings: list[ImpactFindingRow] = Field(default_factory=list)
    threshold: float | None = None
    dataset: str | None = Field(default=None, description="The AVI snapshot release that answered.")
    mode: str | None = None
    sides: list[dict] = Field(
        default_factory=list,
        description="With a threshold: one entry per scored allele, its PHRED interval in the "
        "snapshot (`phred_lo`..`phred_hi`), which side of the threshold it sits (`side`) and "
        "the Atlas's point score `phred` when it resolved one (null otherwise).",
    )
    skipped: str | None = Field(
        default=None,
        description="The skip key of the record `verification.json` holds after the call, "
        "or null when that record says the check ran. Read back from disk: upstream's "
        "result has no such field.",
    )
    recorded_at: str | None = Field(
        default=None, description="`checked_at` of the record on disk after the call."
    )
    record_unchanged: bool | None = Field(
        default=None,
        description="True when the record after this call equals the one before it, field by "
        "field: usually this call kept it (a skip never displaces an earlier answer while the "
        "authored bytes stand), or it wrote an identical record within the same second "
        "(`checked_at` has one-second resolution). Either way `skipped` describes that "
        "earlier run. Null when there is no record.",
    )
    warnings: list[str] = Field(default_factory=list)
    attested: bool = Field(
        description="Whether `verification.json` now carries a `variant_impact_agreement` "
        "record. A module with no variants gets none, deliberately."
    )
    next_step: str | None = None


class LitvarNodeRow(BaseModel):
    """One node LitVar holds under a gene, at one tier, as upstream parsed it."""

    node_id: str
    tier: str
    rsid: str | None = None
    clingen_id: str | None = None
    name: str | None = None
    genes: list[str] = Field(default_factory=list)
    pmid_count: int | None = Field(
        default=None,
        description="What the listing said the node holds. Null where it did not say: "
        "never a zero.",
    )


class LitvarTierRow(BaseModel):
    tier: str
    nodes: int
    counted: int = Field(description="Nodes at this tier whose listing stated a paper count.")
    paper_node_links: int = Field(
        description="Sum of the stated counts: paper-node links, not distinct papers."
    )


class LitvarGeneReport(BaseModel):
    """Every node LitVar holds under a gene symbol, by tier (RM175). Writes nothing."""

    gene: str
    state: Literal["answered", "none", "unchecked"] = Field(
        description="`answered`: nodes came back. `none`: LitVar holds no node under this "
        "symbol. `unchecked`: not asked, or no answer (see `reason`), which says nothing "
        "about what LitVar holds."
    )
    reason: str | None = Field(
        default=None,
        description="Why `unchecked`: `offline`, `unreadable`, or upstream's could-not-ask "
        "reason (`unreachable`, `retired`).",
    )
    detail: str | None = None
    total_nodes: int | None = None
    tiers: list[LitvarTierRow] = Field(default_factory=list)
    without_identity: int | None = Field(
        default=None,
        description="Nodes carrying neither an rsID nor a ClinGen allele id: text a miner "
        "saw under the gene, not an identity to join a row on.",
    )
    nodes: list[LitvarNodeRow] = Field(
        default_factory=list,
        description="Up to `limit` nodes, most papers first; `total_nodes` is the whole count.",
    )
    next_step: str | None = None


class EqtlEffect(BaseModel):
    """One significant (gene, tissue) pair GTEx found for the allele."""

    gene_id: str
    gene_symbol: str
    tissue: str
    slope: float = Field(description="The expression slope on `effect_allele` (GTEx's ALT).")
    slope_se: float
    pval_nominal: float


class EqtlAnswer(BaseModel):
    """What GTEx's eQTL lane says about one placed GRCh38 allele (0.14, RM555): this machine's
    copy, or the registry's through `hint_eqtl` (registry 0.45)."""

    state: str = Field(
        description="Upstream's `GTEX_EQTL_STATES`: `significant` (a pair in scope passed GTEx's "
        "threshold), `tested_null` (GTEx tested it in scope and found none), or `untested` "
        "(GTEx never tested it here, which says nothing either way)."
    )
    chrom: str
    start: int = Field(description="1-based VCF position, as compared.")
    ref: str
    alt: str
    gene_id: str | None = Field(default=None, description="The gene scope asked; null for all.")
    tissue: str | None = Field(default=None, description="The tissue scope asked; null for all.")
    effect_allele: str | None = Field(
        default=None, description="GTEx's ALT when the variant was tested; every slope is on it."
    )
    other_allele: str | None = None
    tested_pairs: int = Field(
        description="(gene, tissue) pairs in scope GTEx tested for this variant, significant "
        "ones included."
    )
    significant: list[EqtlEffect] = Field(default_factory=list)
    release: str = Field(description="The lane's release (`release.json` `dataset`).")
    route: RouteInfo | None = Field(
        default=None,
        description="Where the answer came from: this machine's lane, or the registry's copy "
        "through `hint_eqtl` (registry 0.45). Null when a `lane` path was named.",
    )
    next_step: str
