"""ESSENTIALS — recording that an authored value outranks a source, and reading the queue back.

`RM16`. §2 says this layer may write and revise; what it owes in return is that
every authoring move goes through a log, and that an edit made **against** a source
carries a reason that outranks it. These two tools are that half of the bargain.

Both are essentials because both are bounded by what the caller named — one row,
one field, one spec directory — and neither touches the network.

**Neither of them makes anything pass.** A recorded outrank is downgraded and still
visible: the disagreement between a module and an archive is real and stays
interesting forever. What the record adds is *who decided and why*, so a reader two
source releases later can tell a considered judgement from a careless overwrite.
"""

from __future__ import annotations

import csv
import io
from datetime import UTC, datetime
from pathlib import Path

from anyio.to_thread import run_sync
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from filelock import FileLock
from just_dna_compiler import hints
from just_dna_enricher import lookup as enricher_lookup
from mcp.types import ToolAnnotations

from just_module_creator import overrides, prune, quotes
from just_module_creator.discovery import fulltext
from just_module_creator.logging_setup import get_logger
from just_module_creator.models import OverrideResult, PruneResult, QuoteWriteResult, ReviewQueue
from just_module_creator.net import NetworkServices
from just_module_creator.settings import Settings
from just_module_creator.tools._shared import offline_for, resolve_dir, to_findings
from just_module_creator.tools.refresh import capture_dir, capture_now, finalize_capture

log = get_logger()

AUTHORING_LOG = "logs/authoring.log"

#: The lock beside a module's quote captures, outside the spec directory: one quote write at a time.
LOCK_NAME = "write.lock"

#: How many dropped keys a `prune_rows` answer lists; `dropped_distinct` counts them all.
DROPPED_KEYS_SHOWN = 50


def _prune_refusal(
    table: str,
    unmatched: list[str],
    ambiguous: dict[str, list[str]],
    allow_unmatched: bool,
    kept_rows: list[dict[str, str]],
    unkeyed_kept: int,
) -> str | None:
    """Why a real `prune_rows` run touches nothing, or `None`. A dry run answers the same text."""
    if ambiguous:
        named = "; ".join(f"{v} reaches {', '.join(a)}" for v, a in ambiguous.items())
        return (
            f"{len(ambiguous)} keep value(s) name more than one allele in {table} ({named}). "
            "Which one was meant is your call: name each allele you keep by its key. "
            "Nothing was touched."
        )
    if unmatched and not allow_unmatched:
        return (
            f"{len(unmatched)} keep value(s) match no row in {table} "
            f"({', '.join(v or '\"\"' for v in unmatched[:10])}). A typo there drops the row it "
            "keep. Fix the list, or pass allow_unmatched=true if they are meant to be "
            "absent. Nothing was touched."
        )
    if len(kept_rows) == unkeyed_kept:
        return "The keep-list keeps no row. Nothing was touched."
    return None


def move_line(record: overrides.OverrideRecord, replaced: bool) -> str:
    """The one line an override record publishes in `logs/authoring.log`.

    Three verbs, because the record has three jobs and the log once published only
    one of them. `source_value` is the discriminator between the first two: with one,
    the author read a source and disagreed; without, they authored a cell no source
    supplies — a weight, a conclusion — and calling that "outranks" claims a dispute
    that never happened. Six of the seven records in a 2026-08-31 benchmark were the
    second kind, and this file publishes verbatim (`F71`). The third is a move on a
    whole table (`F104`).
    """
    value = record.authored_value
    return (
        f"{record.recorded_at} "
        + (
            f"table {record.variant_key} {record.field}={value!r} "
            f"(source {record.source_name}; {' '.join(record.reason.split())})"
            if overrides.is_table_scope(record)
            else f"override {record.variant_key} {record.field}="
            f"{value!r} outranks {record.source_name} ({record.source_value!r})"
            if record.source_value
            else f"authored {record.variant_key} {record.field}="
            f"{value!r} (judged; no value from {record.source_name} to disagree with)"
        )
        + f" by={record.recorded_by} human_reviewed={str(record.human_reviewed).lower()}"
        + (" [replaced an earlier record]" if replaced else "")
    )


def append_move(spec_dir: Path, line: str) -> Path:
    """Append one authoring move to the module's own log.

    `logs/**.log` is swept up by every compile and published with **no opt-out**,
    which is exactly why it is the right home: a record that travels with the module
    costs the author nothing and cannot be quietly dropped. It moves no signature and
    no identity — a log is never parsed into rows — so writing one is free.

    Nothing here writes an absolute path or a credential into that file, because
    everything in it is published verbatim.
    """
    directory = spec_dir / "logs"
    directory.mkdir(parents=True, exist_ok=True)
    path = spec_dir / AUTHORING_LOG
    with path.open("a", encoding="utf-8") as handle:
        handle.write(line.rstrip() + "\n")
    return path

    # This said 'in response to a reported mismatch, never ahead of one', full stop, until
    # 2026-08-22 — which contradicted the server's own rule 2, and an unattended run hit it
    # exactly: every edit it made was prompted by its own arithmetic, the checks having come
    # back clean, so it could satisfy one instruction only by violating the other.
    # `source_value` was already the discriminator; the docstring just did not say so. Whether
    # upstream downgrades a check's severity on the presence of a record is their contract
    # question, filed as S52. The digest is of the authored VALUE STRING, not the cell, so two
    # rows corrected to the same value carry the same `value_sha256`; the record is identified
    # by (variant_key, field) and the digest says whether that cell still holds what was
    # justified.


def quote_line(
    key: str,
    pmid: str,
    quote: str | None,
    text_source: str | None,
    change: quotes.Write,
    curator: str,
    reason: str,
) -> str:
    """The one line a quote move publishes in `logs/authoring.log`.

    The quote itself is in `studies.csv`, which publishes too; the line binds it by digest and
    says what it was checked against, so a reader can tell a verified passage from a typed one.
    """
    stamp = overrides.utc_now()
    said, who = " ".join(reason.split()), " ".join(curator.split())
    rows = change.written
    # A replaced quote is named by digest, so the published log shows that one was overwritten.
    replaced = "".join(f" replaced sha256={overrides.value_digest(old)}" for old in change.previous)
    if quote is None:
        return (
            f"{stamp} quote {key} pmid={pmid} provenance_quote cleared rows={rows}{replaced} "
            f"({said}) by={who}"
        )
    return (
        f"{stamp} quote {key} pmid={pmid} provenance_quote sha256={overrides.value_digest(quote)} "
        f"({len(quote)} chars, verbatim in {text_source}) rows={rows}{replaced} ({said}) by={who}"
    )


#: The sentence §2 says a written quote owes: what `quotes_found` means on that row afterwards.
PAIRING_NOTE = (
    "Located and checked here, so `quotes_found` on these rows is now a citation-pairing check "
    "(it catches a quote filed under the wrong PMID), not independent evidence that the claim is "
    "in the paper. The human author holds responsibility for the row either way."
)

#: The literature pass pins a count of an article's quotes, not their text (`_tally_quotes`: "a
#: count is not a fingerprint"), so an edited quote inherits the verdict on the one before it.
REPLACED_NOTE = (
    " It replaced another quote: a `literature.csv` row already written for this article keeps the "
    'old one\'s result until you run `refresh_sidecar(sidecar="literature")`.'
)


def register_provenance(mcp: FastMCP, settings: Settings, services: NetworkServices) -> None:
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Record why an authored value outranks a source",
            read_only_hint=False,
            idempotent_hint=True,
            destructive_hint=False,
        )
    )
    async def record_override(
        spec_dir: str,
        variant_key: str,
        field: str,
        authored_value: str,
        source_name: str,
        reason: str,
        recorded_by: str,
        source_value: str | None = None,
        human_reviewed: bool = False,
    ) -> OverrideResult:
        """Record that an authored value deliberately outranks a source, or that you edited
        a cell.

        **`source_value` is the discriminator.** Given, this is an *outranking claim* —
        you assert the cell beats what that source says — and the ordering binds: read
        the finding first, decide, then record, because a cross-check that flags a row
        is doing one of two indistinguishable jobs (catching a wrong row, or lagging
        behind a module that is right and current) and marking a row outranked *before*
        the mismatch is reported destroys the only signal that catches the first.
        Omitted, this is an *edit log*: you changed a cell and are recording who and
        why, which is the server's rule 2 and waits for nothing — and it is written as
        an authored move, not an outranking one, with `provenance.json`'s `outranks`
        map left empty. Claiming a dispute you never had dilutes the signal a reviewer
        routes scrutiny by, and this log publishes verbatim. One call is one
        `(variant_key, field)` pair with no bulk form, so a column-wide correction is
        that many calls — where the set is too large, write one record and say in
        `reason` how the set was derived. **A move on a whole table** — a trim to a
        key set, a file removed — is one record too: `variant_key` is the table's
        file name (`pharm_variants.csv`), `field` is `rows` or `file`,
        `authored_value` states what was kept and dropped with counts, and `reason`
        how the kept set was derived; `review_queue` lists it as table-scope rather
        than as a row it cannot find. `reason` is prose with no vocabulary on
        purpose, since which of a retraction, a meta-analysis or a larger cohort
        outranks an archive call is a judgement a pick-list would replace with the
        nearest label. It **silences nothing**: the check still reports the mismatch and
        the row stays in the review queue. And `reason` and `recorded_by` are
        **PUBLISHED verbatim** — every compile sweeps `logs/**.log` in with no opt-out
        and a published version is immutable — so write a reason, never a paste: no
        credential, no absolute path, no transcript fragment.
        """
        target = resolve_dir(spec_dir, settings)
        # A `.csv` in the row slot is the table-scope convention (F104), and the only
        # fields it admits are the two the queue can classify; anything else would be
        # a cell record naming a file as its row, which `review_queue` reads as a
        # missing subject and nobody reads as a trim.
        if variant_key.endswith(".csv") and field not in overrides.TABLE_SCOPE_FIELDS:
            raise ToolError(
                f"{variant_key} names a table, so `field` must be one of "
                f"{sorted(overrides.TABLE_SCOPE_FIELDS)}: `rows` for a set of rows kept "
                "or dropped, `file` for the whole table removed. Put the counts in "
                "`authored_value` and how the set was derived in `reason`."
            )
        record = overrides.OverrideRecord(
            variant_key=variant_key,
            field=field,
            authored_value=authored_value,
            source_name=source_name,
            source_value=source_value,
            reason=reason,
            recorded_by=recorded_by,
            human_reviewed=human_reviewed,
            value_sha256=overrides.value_digest(authored_value),
        )

        def write() -> tuple[Path, bool]:
            path, replaced = overrides.upsert(target, record)
            append_move(target, move_line(record, replaced))
            return path, replaced

        path, replaced = await run_sync(write)
        log.info("recorded override %s.%s in %s", variant_key, field, path.name)
        return OverrideResult(
            written_to=str(path),
            logged_to=str(target / AUTHORING_LOG),
            replaced_existing=replaced,
            record=record,
            # The same split as the log line above, and it was missed when that one
            # was made (`F71` fixed the persisted half and left this). The
            # unconditional sentence told an author who had recorded an *authored*
            # cell that "the cross-check still reports this mismatch" — there was no
            # mismatch, no source and nothing to downgrade, so the one field the
            # caller reads back described a mode it had not used. A returned note is
            # the tool's answer to what just happened; getting it wrong is the same
            # defect as getting the log wrong, one field over.
            note=(
                (
                    "Recorded as a table-scope move: the counts and the derivation are "
                    "the record, and `review_queue` lists it apart from cell records. "
                    "It deleted nothing — the rows are already gone or kept by your "
                    "hand, and this is the attribution."
                )
                if overrides.is_table_scope(record)
                else (
                    "Recorded, not resolved. The cross-check still reports this mismatch "
                    "and the row stays in `review_queue` — a recorded outrank is "
                    "downgraded, never passed."
                )
                if source_value
                else (
                    "Recorded as an authored cell, not an outrank. No source supplied a "
                    "value here, so nothing was disputed and nothing is silenced: the "
                    "record is the attribution, and `review_queue` ranks it by the "
                    "judgement it carries rather than by a disagreement."
                )
            ),
        )

    # The trim was a hand move with a table-scope log record until 2026-09-24 (F104), and
    # module-curate says in bold that no tool makes it. That still holds: the keep-list is
    # the decision and it arrives as an argument; this applies it and decides nothing —
    # "making decision != executing it", in the owner's words (CLAUDE.md §10). Hence the
    # refusals on an unmatched keep value and on one reaching several alleles: guessing that a
    # typo meant the nearby rsID, or which allele at a position was meant, would be the tool
    # deciding. Rows are destroyed, so the capture-then-verify rule from refresh_sidecar
    # applies, reusing its capture root outside the spec directory.
    #
    # F231: one `key_column` could not name both shapes `draft_from_clinvar` writes into one
    # variants.csv (rsID rows and positional rows, RM449), so by default a value is matched
    # against the row's variant identity (`prune.identities`). F232: the dry run answers the
    # refusal the real run gives, and a trim of a locus table says which studies it orphaned.
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Apply an author's keep-list to one authored table",
            read_only_hint=False,
            idempotent_hint=True,
            destructive_hint=True,
        )
    )
    async def prune_rows(
        spec_dir: str,
        table: str,
        keep: list[str],
        reason: str,
        recorded_by: str,
        source_name: str,
        key_column: str | None = None,
        allow_unmatched: bool = False,
        dry_run: bool = False,
    ) -> PruneResult:
        """Keep only the rows of one authored table that `keep` names.

        **The keep-list is the curation decision, and it is yours; this tool makes
        none.** By default a value names a row by its variant identity: an rsID,
        `chrom:start:ref:alts` (one allele, as `validate_module` prints it),
        `chrom:start:ref`, or a `variant_key`, so one list can mix rsID and positional
        rows. A value reaching several alleles, or matching no row, is refused
        (`allow_unmatched=true` lets the second through); rows naming no variant are
        kept. In a table without `alts` (`studies.csv`) an allele key also matches its
        position, so the list that trimmed `variants.csv` trims its studies.
        `key_column` matches one column exactly instead, for a table with no identity;
        there `""` in `keep` keeps the rows whose cell is empty, which otherwise go.

        `dry_run` writes nothing and answers the same refusal a real run gives.
        Trimming a locus table reports the `studies.csv` rows it orphaned. The old
        table is copied **outside** the spec directory and hash-verified before
        rewriting. Derived sidecars are refused (use `refresh_sidecar`), and so is a
        trim that keeps nothing. One table-scope record is logged; `reason` and
        `recorded_by` publish verbatim.
        """
        target = resolve_dir(spec_dir, settings)
        path = target / table
        if not table.endswith(".csv") or "/" in table or table != path.name:
            raise ToolError(f"{table!r} is not a table file name in the spec directory.")
        if table in hints.DERIVED_TABLE_MODELS:
            raise ToolError(
                f"{table} is a machine-written sidecar; trimming it by hand is overwritten by the "
                "next pass. Re-derive it with refresh_sidecar, or correct a row with an overlay."
            )
        if not path.is_file():
            raise ToolError(f"{table} is not in {target.name}.")
        if not keep:
            raise ToolError("An empty keep-list removes the table; do that by hand and log it.")

        def run() -> PruneResult:
            raw = path.read_bytes()
            text = raw.decode("utf-8")
            newline = "\r\n" if b"\r\n" in raw.split(b"\n", 1)[0] + b"\n" else "\n"
            reader = csv.DictReader(io.StringIO(text, newline=""))
            header = list(reader.fieldnames or [])
            rows = list(reader)
            # `""` is a decision only against a column: there it names the rows whose cell is
            # empty (F335). An identity list has no such row to name; unkeyed ones are kept.
            wanted = sorted({k.strip() for k in keep if k.strip() or key_column is not None})
            if key_column is None:
                if not prune.identity_mode(header):
                    raise ToolError(
                        f"{table} carries no variant identity (rsid, or chrom and start); name "
                        f"the column to match with key_column. Its columns are {', '.join(header)}."
                    )
                label = prune.IDENTITY_LABEL
                chosen = prune.select(rows, header, wanted)
                kept_rows, gone = chosen.kept, chosen.gone
                unmatched, ambiguous = chosen.unmatched, chosen.ambiguous
                unkeyed_kept, blank = chosen.unkeyed_kept, 0
                gone_keys = {prune.allele(r) or "" for r in gone} - {""}
            else:
                if key_column not in header:
                    raise ToolError(
                        f"{table} has no column {key_column!r}; "
                        f"its columns are {', '.join(header)}."
                    )
                label = key_column
                wanted_set = set(wanted)
                kept_rows = [r for r in rows if (r.get(key_column) or "").strip() in wanted_set]
                gone = [r for r in rows if (r.get(key_column) or "").strip() not in wanted_set]
                present = {(r.get(key_column) or "").strip() for r in rows}
                unmatched, ambiguous, unkeyed_kept = sorted(wanted_set - present), {}, 0
                blank = sum(1 for r in gone if not (r.get(key_column) or "").strip())
                gone_keys = {(r.get(key_column) or "").strip() for r in gone} - {""}
            dropped_keys = sorted(gone_keys)
            orphans, orphans_why = (
                prune.orphaned_studies(target, table, rows, kept_rows) if gone else ([], None)
            )
            orphan_keys = sorted(set(orphans or []))
            result = PruneResult(
                table=table,
                key_column=label,
                dry_run=dry_run,
                rows_before=len(rows),
                kept=len(kept_rows),
                dropped=len(gone),
                dropped_keys=dropped_keys[:DROPPED_KEYS_SHOWN],
                dropped_distinct=len(dropped_keys),
                dropped_keys_truncated=len(dropped_keys) > DROPPED_KEYS_SHOWN,
                blank_key_rows=blank,
                unkeyed_kept=unkeyed_kept,
                unmatched_keep=unmatched,
                ambiguous_keep=ambiguous,
                orphaned_studies=None if orphans is None else len(orphans),
                orphaned_study_keys=orphan_keys[:DROPPED_KEYS_SHOWN],
                orphaned_study_keys_distinct=None if orphans is None else len(orphan_keys),
                orphaned_study_keys_truncated=len(orphan_keys) > DROPPED_KEYS_SHOWN,
                orphans_not_counted=orphans_why,
            )
            if orphans:
                result.next_step = (
                    f"{len(orphans)} studies.csv row(s) now cite one of {len(orphan_keys)} "
                    "variant(s) this trim removed "
                    "(validate_module warns study_variant_orphan). To drop them, run prune_rows "
                    "on studies.csv with the same keep list: an allele key matches its position "
                    "there, and a study row naming no variant is kept. Pass allow_unmatched=true "
                    "if a kept variant has no study row."
                )
            refusal = _prune_refusal(
                table, unmatched, ambiguous, allow_unmatched, kept_rows, unkeyed_kept
            )
            if refusal:
                result.refused = refusal
                return result
            if dry_run or not gone:
                return result
            stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
            directory = capture_dir(settings, target, f"prune-{table}")
            capture, verified = capture_now(
                directory,
                path,
                {"table": table, "rows": len(rows), "captured_at": stamp, "key": label},
            )
            if not verified:
                result.capture = str(capture)
                result.refused = (
                    f"The capture at {capture} did not read back byte-identical, so {table} "
                    "was not rewritten."
                )
                return result
            out = io.StringIO(newline="")
            writer = csv.DictWriter(out, fieldnames=header, lineterminator=newline)
            writer.writeheader()
            writer.writerows(kept_rows)
            path.write_text(out.getvalue(), encoding="utf-8", newline="")
            result.capture = str(finalize_capture(directory, stamp))
            summary = f"kept {len(kept_rows)} of {len(rows)} by {label}; dropped {len(gone)}"
            record = overrides.OverrideRecord(
                variant_key=table,
                field="rows",
                authored_value=summary,
                source_name=source_name,
                reason=reason,
                recorded_by=recorded_by,
                value_sha256=overrides.value_digest(summary),
            )
            _, replaced = overrides.upsert(target, record)
            result.logged_to = str(append_move(target, move_line(record, replaced)))
            result.record = record
            return result

        return await run_sync(run)

    # RM149, from F45: putting a located passage into `provenance_quote` was a hand edit with a
    # typed log line, so nothing checked the passage before it landed and nothing tied the log to
    # what changed. One tool per decided move, never a cell writer: `weight`, `clin_sig` and
    # `conclusion` stay the pilot's, and a general `write_cell` would put this same tooling behind
    # them. The passage is checked against the text this call retrieves, with upstream's own
    # `quote_matches`, which is the test `quotes_found` runs; that is why the note says what the
    # check means afterwards. The title is read from PubMed rather than guessed from the fulltext's
    # first line, and an unread title refuses: the 3668 title-quotes of S54 are the case it exists
    # for. Several rows for one variant and PMID (strata, populations) are refused unless the
    # caller says the passage stands for each, since which row a passage supports is a reading.
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Write a located provenance_quote, checked against the paper",
            read_only_hint=False,
            idempotent_hint=True,
            destructive_hint=False,
            open_world_hint=True,
        )
    )
    async def write_provenance_quote(
        spec_dir: str,
        pmid: str,
        key: str,
        quote: str | None,
        curator: str,
        reason: str,
        all_matching: bool = False,
    ) -> QuoteWriteResult:
        """Put a passage you located into `provenance_quote` on the `studies.csv` row that
        cites `pmid` for the variant `key` names (an rsID, `chrom:start:ref`, or a
        `variant_key`), and add `curator` to that row's `curator` cell.

        It fetches the paper as `fetch_fulltext` does and refuses a quote that is not
        verbatim in the retrieved text (whitespace and case folded, the test `quotes_found`
        applies), a quote that is the article's title or a piece of it, and a call where
        nothing was retrieved, only an abstract lacking the passage came back, or the title
        could not be read: those three are unchecked, not verdicts. Several rows for that variant
        and PMID are refused unless `all_matching=true` says the passage supports each.
        Cost: one fulltext read and one PubMed title lookup per call. `quote=null` clears
        the cell, offline, keeping `curator`.

        `studies.csv` is copied outside the spec directory and verified before it is
        rewritten, and one line goes to `logs/authoring.log`. `curator` and `reason` publish
        verbatim with every compile: a name or model id, and a reason, never a path or a
        paste. Once written, `quotes_found` on that row is a citation-pairing check, not
        evidence that the claim is in the paper.
        """
        target = resolve_dir(spec_dir, settings)
        path = target / quotes.STUDIES
        if not path.is_file():
            raise ToolError(f"{quotes.STUDIES} is not in {target.name}.")
        if not curator.strip() or not reason.strip():
            raise ToolError("Say who located the passage (`curator`) and why (`reason`).")
        if quote is not None and not quote.strip():
            raise ToolError("An empty quote writes nothing; pass quote=null to clear the cell.")
        if quote is not None and offline_for(settings, False):
            raise ToolError(
                "Checking a quote needs the paper, and the server is configured offline "
                "(JMC_OFFLINE). Clearing a cell (quote=null) works offline."
            )

        # Read once here for the refusals that cost no request; `write` reads again under the
        # lock, after the network, so a quote written meanwhile by another call is not lost.
        early = quotes.read(await run_sync(path.read_bytes))
        indices = quotes.matching(early, key, pmid)
        result = QuoteWriteResult(key=key, pmid=pmid, rows_matched=len(indices))
        result.refused = quotes.match_refusal(early, indices, key, pmid, all_matching)
        if result.refused:
            return result

        if quote is not None:
            got = await run_sync(
                lambda: fulltext(services, pmid=pmid, pmcid=None, doi=None, max_chars=None)
            )
            result.findings.extend(got.findings)
            result.text_source = got.text_source
            if not got.text:
                result.refused = (
                    f"Nothing was retrieved for PMID {pmid}, so the quote is unchecked, not "
                    "refused on its content: the findings say why (an outage reads as one). "
                    "Nothing was written; call again."
                )
                return result
            found = quotes.verbatim(quote, got.text)
            if not found and got.text_source == "abstract":
                # An abstract miss is not a verdict: the passage may be in the body.
                result.refused = (
                    f"Only the abstract of PMID {pmid} came back, and the quote is not in it, so "
                    "whether it is verbatim in the paper is unchecked. Nothing was written; call "
                    "again when the fulltext answers."
                )
                return result
            result.verbatim = found
            if not result.verbatim:
                result.refused = (
                    f"The quote is not verbatim in the {got.text_source} retrieved for PMID "
                    f"{pmid}. Copy the passage as the paper prints it; a paraphrase is not a "
                    "provenance quote. Nothing was written."
                )
                return result
            hint = await run_sync(
                lambda: enricher_lookup.lookup_citation(
                    pmid=pmid, doi=None, offline=False, clients=services.lookup_clients
                )
            )
            result.title = getattr(hint, "title", None)
            result.findings.extend(
                quotes.availability_findings(
                    to_findings(getattr(hint, "findings", [])), pmid, result.text_source
                )
            )
            refusal = quotes.title_refusal(quote, result.title)
            if refusal:
                result.refused = refusal
                return result

        directory = capture_dir(settings, target, f"quote-{quotes.STUDIES}")

        def write() -> QuoteWriteResult:
            directory.mkdir(parents=True, exist_ok=True)
            with FileLock(str(directory / LOCK_NAME)):
                return write_locked()

        def write_locked() -> QuoteWriteResult:
            table = quotes.read(path.read_bytes())
            rows = quotes.matching(table, key, pmid)
            result.rows_matched = len(rows)
            result.refused = quotes.match_refusal(table, rows, key, pmid, all_matching)
            if result.refused:
                return result
            change = quotes.apply(table, rows, quote, curator)
            result.previous_quotes = change.previous
            result.curator = change.curator
            if not change.written:
                result.note = "Every matched row already held this; nothing was written or logged."
                return result
            stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
            capture, verified = capture_now(
                directory, path, {"table": quotes.STUDIES, "captured_at": stamp, "key": key}
            )
            if not verified:
                result.capture = str(capture)
                result.refused = (
                    f"The capture at {capture} did not read back byte-identical, so "
                    f"{quotes.STUDIES} was not rewritten."
                )
                return result
            path.write_text(quotes.render(table), encoding="utf-8", newline="")
            result.capture = str(finalize_capture(directory, stamp))
            result.rows_written = change.written
            line = quote_line(key, pmid, quote, result.text_source, change, curator, reason)
            result.logged_to = str(append_move(target, line))
            result.note = (
                "Cleared. The rows keep their curator; the log says why."
                if quote is None
                else PAIRING_NOTE
                + (REPLACED_NOTE if any(old != quote for old in change.previous) else "")
            )
            return result

        written = await run_sync(write)
        log.info("provenance_quote %s pmid=%s rows=%d", key, pmid, written.rows_written)
        return written

    @mcp.tool(
        annotations=ToolAnnotations(
            title="The overridden rows a reviewer should open first",
            read_only_hint=True,
            idempotent_hint=True,
        )
    )
    async def review_queue(spec_dir: str) -> ReviewQueue:
        """Rank the rows where somebody overruled a source. Offline; writes nothing.

        A review pass has had no priority list: a reviewer opens a module and picks
        somewhere to start. **These are the rows to start with.** They are the
        highest-value judgements in the module and the easiest to forget — whoever
        wrote the justification understood it, and six months and two source releases
        later nobody remembers whether the retraction that motivated it was itself
        superseded.

        Three states, and the third is not a pass:

        * **`standing`** — the module and the archive still disagree. Read the reason
          and decide whether it still holds.
        * **`resolved`** — the archive now agrees with the authored value. The
          override turned out to be **right**, which is the only evidence anywhere in
          this format that an authored judgement was later vindicated, and the record
          is retirable.
        * **`unknown`** — the question could not be put offline. **Not agreement.**
          Only `clin_sig` has the archive's current answer recorded inside the module,
          in `clinical_assertions.csv`; without that sidecar, or for any other field,
          nothing here can say.

        `still_bound` is three-valued and `null` is not `false`. **`false` is the one to
        read first**: the authored cell was edited again after the record was written, so
        the reason on file no longer describes the value it is attached to. A variant is
        several rows, so a record may name one cell's value or the joined rendering
        `current_value` shows for all of them; both bind. **`null` means there is no such
        cell to compare** — the row is gone, or `variants.csv` does not carry that
        column — so nobody edited anything and the question could not be put.
        Those are counted separately, as `unbound` and `subject_absent`.
        """
        target = resolve_dir(spec_dir, settings)
        queued = await run_sync(lambda: overrides.review_queue(target))
        _, foreign = await run_sync(lambda: overrides.read_records(target))
        return ReviewQueue(
            spec_dir=str(target),
            total=len(queued),
            unbound=sum(1 for q in queued if q.still_bound is False),
            subject_absent=sum(1 for q in queued if q.still_bound is None and q.scope == "cell"),
            table_scope=sum(1 for q in queued if q.scope == "table"),
            retirable=sum(1 for q in queued if q.mismatch_state == "resolved"),
            entries=queued,
            other_provenance=list(foreign),
        )
