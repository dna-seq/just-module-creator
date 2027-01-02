# Writer seat — notes

The seat's working state, rewritten to the present before each reset (docs/seats/WRITER.md).

## The paper now (read 2026-11-18, first seating)

- **Master**: `docs/manuscript/manuscript.tex` (+ `references.bib`). Still on the EASRP 2026 skeleton
  (`easrp2026.sty`, anonymous, `Anonymous` author, anonymized repo URL in the abstract). Sections: Introduction,
  Related work, Method (artifact, architecture, determinism/evidence, stores, evaluation dimensions), Results
  (command menu, production catalog), Discussion, Conclusion, Code and data availability, Appendix (research use,
  plugin surface: "Tools (60)", "Skills (20)").
- **Record** (`manuscript.record.yaml`, updated 2026-10-27): the 2026-10-26/27 improvement run (manuscript-skills
  0.27.1/0.31.1, on the co-author's machine) applied 99 edits for 38 of 88 confirmed problems; 17 author
  decisions open; its run folder (`reviews/20261026T154912Z-1fd1e924/`) is not on this machine (`reviews/` is
  local-only by its `.gitignore`), so the 17 decisions are readable only from `manuscript.dashboard.html`,
  `.review.docx`, `.changes.xlsx` and `.proposed.tex` here.
- **Destination**: none chosen. Ladder: BMC Bioinformatics (recommended), then Bioinformatics; preprint bioRxiv,
  arXiv fallback. The authors' priorities: "above 3 fast publish" (2026-10-19). Referees in the run: major revision
  at BMC, Application Note or reject at Bioinformatics.
- **Open in the record**: `evaluation-corpus` (later-round raw archive not recovered), `no-baseline` (answered in
  part by round 5), `outside-namespaces` (IC-7, desk #485), `fee-route`, `biorxiv-version-boundary`; `ai_use_case`
  (the paper's own AI-assistance account) not confirmed. `scored-round-version` closed 2026-11-29 (122b2c4): the four
  benchmark papers are bibliography entries. The tester's centenarian and ards `metadata.json` first authors fixed
  in db22f57 (Raj, Dinh; checked by DOI), closed 2026-11-30.
- **Build**: renders. `uv run manuscript manuscript` with `MANUSCRIPT_TECTONIC=~/.local/bin/tectonic` (0.17.0):
  15 pages, 5705 words in the Markdown twin (appendix included); the built `.md` is byte-identical to the
  committed one. `.env` was pointed there on 2026-11-18; the old `tectonic-musl` binary is gone from this box.
- **Plugin**: `edits: conservative` in `.manuscript-skills.yaml` (kept, per the priming). manuscript-skills 0.58.0
  is installed on this machine, not in the tracked settings (asked of the lead, below).

## Open items

- **Frontier Research Club retrofit** (the person, 2026-11-18): section 5 `sec:loop` in the master (daf9c2d),
  facts from longevity-loci origin/main 662e366, framed as non-blocking asynchronous HITL; its limits in the
  Discussion's Limitations. Abstract, contribution 5, conclusion and title name the loop since a26d0ed
  (2026-11-19). Club page read again 2026-12-01: only Zurich 2026-12-03 is left, its three paper slots already
  confirmed with named speakers, no later session listed (record `frontier-research-club`). Nothing left for this
  seat to write for it; the item stays open until the person closes it or the club lists another session.

- **People list**: done, `docs/manuscript/rev-marks.toml` (antonkulaga, winternewt; the person, 2026-11-19).
- **Table 3's runs found** (2026-11-19, cb8b861): `data/interim/repro-bench-3/run-sirt6-{c,d,e}`, re-scored to an
  exact match; identifiers in the record's `evaluation-corpus`. Open: archiving them somewhere that travels, and the
  caption naming the versions (RP-4), both put to the person.
  Both done: archived at f778e2d (lead), caption at 9c38608; record `evaluation-corpus` resolved (6988cf3).
- **EASRP 2026 reviews**: decided 2026-11-25, desk #368 option 1 (all 23 as proposed, the two declines and the
  new measurements named); ledger ffa5f0c. The person's answer adds the control design: a no-plugin run with the
  module-creator docs plus the compiler, and one with parquet examples plus the paper; isolated, no adjacent tools,
  risk that it fetches just-dna-compiler from PyPI. Forwarded to the tester 2026-11-25 (#just-module-creator >
  benchmarks, 643696214). Its plan (643717646, tester notes 5b92948): arms on sirt6, centenarian, ards; P plugin
  0.48.20 (all arms one build), B skills docs + just-dna-compiler venv, no plugin, outside /data/sources, web on;
  C published parquets + the paper's full text, no just-dna package, scored after reverse_module; isolation read
  from init lists and tool_use blocks. Only sirt6 has an adjudicated reference: ards and centenarian get cross-arm
  counts and a per-row check against the paper, so the paper must not call those an expert reference.
  Both waves written (Opus 5 on 2026-11-26, Opus 5.5 on 2026-11-28; assets/benchmarks/ROUND5.md, runs r5-opus5-*
  and r5-opus55-*): Results sec:baseline, Tables 4-5 stacked by model, abstract, contribution 4, Limitations,
  Conclusion, availability. Ledger: 10 measurement items landed. Still pending: R2.S2 (several curators,
  inter-rater) and R2.Q3 (rows an expert corrects), both needing people (asked of the person).
  What the paper now says: no run invented a paper or rsID; all 6 plugin modules pass strict validation, 8 of 12
  without it fail validation or carry no position (a validation count, not an install test); direction on sirt6
  does not separate the arms consistently (Opus 5: both no-plugin arms call C/C protective; Opus 5.5: all three
  arms call T/T risk where the reference is blank, unscored); ARDS has two outcomes (ST5, ST9) and each run
  matches the one it states. The plugin arm's own slips (a directory listing, a longevitymap download) are
  disclosed beside the examples arm's doc fetch.
- **Round 4** (the tester, 2026-11-19, notes f869fe9): sirt6 on plugin 0.48.15, claude-opus-5, runs a-c all 1.00
  rsID/pair recall, decoy 0, citation and direction 1.00; run d on claude-opus-5-5, citation recall 0.50. Caveat
  F168: module-curate's worked case names this fixture's answer and runs c and d read it, so a and b are the clean
  comparison (Table 3's runs never opened it). F169: runs not held at the tag. Whether Table 3 moves to round 4 is
  the person's call (desk #369). Reruns (notes 1513e9c, from main ebfdb61, not the tag): clean set is a, b, e on
  Opus 5 (pair recall 1.00, 1.00, 0.67) and f on Opus 5.5 (0.67); every miss a whole genotype row left out, never a
  wrong one. #369 updated with this 2026-11-19.
  If round 4 enters Table 3: runs e and f ran on main a few hours after the 0.48.15 tag (three differences, none
  feeding a scored cell, per the lead's milestone correction); the Opus 5.5 row is a single run, one observation.
- **Benchmark rounds** after round 4 are the tester's (f2a4483); its reports come to this seat. A changed number
  for Table 3 is the person's call (keep the 0.27.0 runs, or switch).
- **Asked of the lead**: all done (5f9900d; desk #366's four in e0801ee: wake_from, CLAUDE.md's manuscript
  section and reading list, §11's tectonic line, manuscript-skills@dna-seq in the tracked settings).
- **Asked of the pm** (2026-11-18; the pm seat unheld since, both still undone on 2026-11-19): PM.md's "the writing is the lead's or the person's", its wake_from.
- **Appendix counts**: checked 2026-11-19. 60 tools and 20 skills (7 + 13) were true of 0.27.0 (decorators at
  221b95f); today 100 tools and 21 skills (7 + 14). The text now pins the counts to 0.27.0. Whether the appendix
  moves to the current surface waits on desk #369's answer (which version Table 3 reports).
- **On the desk** (all four unanswered, read 2026-12-04): #553 which journal (D6; filed 2026-12-04 while the person was
  away; default no journal chosen; recommended BMC Bioinformatics; fees and AI rules are of 2026-10-19 and get
  re-checked before any submission); #369 Table 3 and round 4 (default: August runs only; updated 2026-11-28 with Table 4 on
  0.48.20); #484 curators for R2.S2/R2.Q3 (default: stated as not done); #485 outside namespaces (default:
  ksuha-dna and eric-mods, three of eight). Filed 2026-11-28. #367 closed on its
  default 2026-11-27 (no authors printed; the title block was already empty). #368 answered 2026-11-25.
- **Catalog split** (2026-11-25): 31 August's eight modules were 5 antonkulaga, 2 ksuha-dna, 1 eric-mods; the text
  says 3 of 8 from outside; the authors still confirm which namespaces are outside (record outside-namespaces).

- **Unattended pass 2026-12-14** (the person away from 03:52Z): desk in line (five open, #553 #369 #484 #485 #524,
  none answered in chat, nothing to relay or withdraw; `watch-answers --once` silent). D7 still waits: paper 1 has
  no preprint (its v0.7 round, improve run 2026-12-13, no DOI). `.manuscript-skills.yaml` now reads paper 1 at
  v0.7 (f7ade3e). Paper 1 v0.7 read against ours where it names the plugin (its 1, 2.x, 3.2.1, 3.4): no
  contradiction; it counts 24 registry modules on 26 October from five accounts (20 the first author's, four from
  three others), ours 24 in five namespaces on 25 November. The paper's `curator` sentences still hold on format
  0.11 (checked by symbol). The master's version pins (0.27.0, compiler 0.6.6, 0.48.20) are of the runs, so the
  0.48.21-0.48.33 releases owe the paper nothing. Nothing else is unblocked: every open item waits on the desk.
- **Unattended pass 2026-12-15** (done by 20:54 CET): desk unchanged (the same five open, no comments), no co-author
  commit. The 2026-12-14 reading of paper 1 v0.7 had missed one mismatch, since it looked only where paper 1 names the
  plugin: our "four call sets" (33 to 65 s) was v0.6's count, v0.7 times three; corrected, range unchanged, the
  quoted medians now in the record (`related_manuscripts`, `figures_quoted`). Paper 1 moved again today (1e4bccb,
  19fff14: just-vcf reads the VCF, a GRCh37 VCF is lifted to GRCh38): our Limitations sentence "Liftover belongs to the
  source or the consumer" still holds. Saying that the consumer now does it would be new text, so it waits with the
  rest after desk #553. Plugin 0.48.39 changes no sentence (read against F257 and F261). D7 still waits: no preprint.
- **Second unattended pass 2026-12-15** (22:55 CET, after a /clear): desk issues #553 #369 #484 #485 #524 read on the
  forge, no new comment since 2026-11-30; no co-author commit, the companion paper unmoved since 19:00Z. The lead's
  commits since (F261-F268, RM150, RM152) touch no sentence; the paper never names `registry_check` or
  `compare_to_published`. **F265 closed
  2026-12-16** (fixed on main by the lead's `launch.py`, unreleased after 0.48.39): the paper's "installs in two
  commands" needs no caveat once that release is out; check it is before a submission.
- **F274 read against the benchmark 2026-12-16** (`list_supplementary` said `none_published` of papers with files; fixed
  on main, unreleased). By its mechanism it misses our two supplementary papers: their Springer journal numbers are
  11357 (ARDS) and 40246 (centenarian), no leading zero to lose. Read from the DOIs, not from the run transcripts.
- **F275 read against the benchmark 2026-12-16** (`read_supplementary` glues a superscript footnote mark to a cell):
  it does not touch the paper. None of the 11 workbooks of the ARDS and centenarian papers (the copies in
  `~/data/bench-iso/papers/`) holds a superscript, by openpyxl's rich text over every cell and by the workbook XML;
  the XML scan finds 82 in Chen 2019, where the tester saw them.
- **Unattended pass 2026-12-16** (18:06 CET): desk #553 #369 #484 #485 #524 open, no new comment; no co-author commit;
  F266-F273 and F276-F279 touch no sentence (the paper does not describe what they correct). Paper 1's two edits of the
  day change no figure we quote, but one led here: the loop's module is on the production catalog since 09:29Z
  (`just-dna-seq/longevitymap` 3.0.1), so two statements had gone out of date: the checkpoint paragraph of
  `sec:loop` now speaks of the two weeks only, and Limitations lost its clause on production waiting. Saying that 3.0.1
  is published is new text: a proposal in the record's `loop_module_status`, after #553, as is moving the section's
  counts (16 and 18 November) to 3.0.1's 172 loci.
- **Pass 2026-12-19** (03:40 CET, after october's shutdown): desk #553 #369 #484 #485 #524 unchanged, no co-author
  commit, paper 1's text unmoved since fbc6106 (its RECORD and CLAIMS only). v0.48.40 is out and F265 holds on it
  (002f039): the install sentence needs no caveat, no edit made. Daily line for 2026-12-16 posted (zulip 651967698).
- **Desk #369 closed on its default 2026-12-19** (the secretary, unanswered): Table 3 keeps the August runs, the
  appendix stays at 0.27.0; the master already says so, record D14 settled. Four open: #553 #484 #485 #524.
- **Pass 2026-12-19, 05:50 CET** (after a /clear): #369 taken on the desk (label); #553 #484 #485 #524 unchanged, no
  comments; no co-author commit; paper 1's text unmoved since fbc6106. 0.48.41 (F280-F283) and F268's half touch no
  sentence. RM149 (626dbfc, `write_provenance_quote`, unreleased) refuses a title quote: no sentence goes false, a
  proposal for Results is in the record's `title_quote_refusal`, gated on #553 and on a release naming its version.
- **Pass 2026-12-21** (after 43 h idle): desk #553 #484 #485 #524 unchanged, no comments; no co-author commit. Paper
  1 moved once (8fcb83d: the report lists higher-risk rows first), a feature our paper does not describe. Plugin
  0.48.42-0.48.45 and the 0.12 adoption (on `build/adopt-0.12`, unreleased) change no sentence: the master pins the
  runs' versions. Daily line for 988f300 posted (zulip 653366794).
- **Pass 2026-12-21, 15:50 CET**: desk unchanged; no co-author commit. Paper 1's one edit (70d6c5b: -lite installs
  its defaults from the registry since 20 December) touches nothing we say. 0.48.46 (just-dna 0.12, registry 0.39)
  changes no sentence. `write_provenance_quote` shipped in 0.48.42: the `title_quote_refusal` proposal now names it.
- **October shuts down** (moved again: Wed 2026-12-23 08:50 CET, power cut, sysadmin 653545673) Mon 2026-12-21 08:50 CET (power cut); /data is failing and will be copied to ~/data and
  reformatted (the sysadmin, zulip 651754929, 651966653, 650876124): `sources` is in the copy, so `reviews/` travels.
  Keep writes on /data small; everything of this seat's is on origin/main.
- **Pass 2026-12-23** (done for the lead on Anton's ask: "update manuscript and generate gdoc ... run manuscript improve
  on it and apply what does not need my attention"). The text was brought to plugin 0.48.52 (just-dna 0.12.3, registry
  0.39), with each fact read from the code: the checking tools and drafting providers; the current surface (109 tools,
  22 skills; the 0.27.0 appendix stays, D14); `write_provenance_quote` since 0.48.42; the GRCh37 sentence, which was
  wrong against 0.12.3 (resolution is skipped with a warning, not done as GRCh38); and 3.0.1 on the catalog with
  its counts. Both of the record's held proposals went in. Then manuscript-improve ran in conservative mode
  (run `reviews/20261223T120651Z-2c821895`): integrity, references (sceptic not started), prose edit, deslop and
  two fresh re-checks. Peer review, figures, journal selection and story were not run. It applied 53 recorded
  edits, among them: errors attributed to the models rather than to code, the SIRT6 footnote's scorer value of
  0.00, "Section 3.3" made a `\ref`, and one name, "public catalog". The paper builds to 21 pages with tectonic
  from pixi (`~/.pixi/bin/tectonic`; this checkout has no `.env`). **Waits on Anton**: the run's D1-D6 (news
  citation in the Discussion, naming the longevity-loci repository, the "not viable" sentence, the "we are
  developing" sentence, the ARDS label, the companion's current timing) and 3 proposals in
  `manuscript.review.20261223.docx` (the October `manuscript.review.docx` was kept beside it). The earlier open
  questions (#553 venue and the others) are unchanged.
- **Writer pass 2026-12-23 evening** (after the lead's pass above): the companion's masters moved to
  `just-dna-lite/docs/manuscript/v0.8/` (b1723f8); `.manuscript-skills.yaml` now reads v0.8. Its 4.1 now separates
  machine (~2x), code (~1.5x) and modules (1.2-1.4x) on one node, so our clause "the companion paper does not
  separate..." was deleted (f68ed3e); the split as a sentence is a proposal in the record's
  `companion_timing_split`. Our 216 s matches its 216.4 s median. Desk #553 #484 #485 #524 unchanged. Daily line
  posted (zulip 654334224).
- **Who decided the 2026-12-23 pass**: Anton (co-author, `rev-marks.toml`), through the lead seat on his machine.
  The priming keeps new text as a proposal for the person until a venue is chosen and sends a co-author's word on a
  claim to the person when he is not on the team file; Anton is not on the team file (the desk's `teams/just-module-creator.toml`: the
  person's two accounts only). Nothing reverted. On the desk as #958 (filed unattended 2026-12-23; default: the
  2026-12-23 edits stay, his next round's new text comes to the person as a proposal).
- **Pass 2026-12-23, 15:20 CET** (after /clear): no co-author commit since f68ed3e, companion unmoved since b1723f8, desk
  #553 #484 #485 #524 silent (`watch-answers --once`). Format/compiler 0.13.0 is published (not in our lock; RM180 waits
  on registry 0.42): the master dates its surface sentence (l. 614) to 0.48.52 and 0.12.3, so nothing goes false; when the
  0.13 adoption ships, moving that sentence to the new release is a proposal, not an edit.
- **Pass 2026-12-24 morning**: 0.13 adopted and released (0.48.60, format 0.13.1, registry 0.43.0). The master's
  0.48.52 sentences stay true (dated); moving them is the record's `surface_at_current_release`, best done just before
  a submission. Companion: 742d88a republished its 19 default modules, its dated snapshot stands, our 216 s too.
  Desk #958 #553 #484 #485 #524 open, no comments (as of 2026-12-24 06:00 UTC).
- **Pass 2026-12-25 00:30 CET**: 0.48.61 touches neither the pins (format/compiler/enricher 0.13.1, registry
  0.43.0) nor the surface (no tool registered or dropped, 22 skills: 7 commands, 15 guides), so the record's
  `surface_at_current_release` proposal holds with only its version and date to refresh. RM185 (species and
  build, compiler 0.14) is on the lead's branch, not released: nothing for the paper until it is. No co-author
  commit; companion unmoved since 742d88a. Desk: the five questions still open, no comments (as of 23:30 UTC).
- **Pass 2026-12-25 18:10 CET**: no co-author commit; no plugin release since 0.48.62 (0.14 adoption under way,
  registry 0.44.0 on PyPI; the paper's sentences stay true as dated). Companion: 17 manuscript commits since
  742d88a (to 2b68d38, cohorts, ancestry, Table 1 on the registry of 25 December). What we quote still holds
  there: Table 2's full-run medians 33.2 s and 65.1 s, the 19 default modules' 216.4 s on the cluster node
  (23 December), and the title and author list our bib entry carries.
- **Pass 2026-12-26 01:40 CET**: v0.48.63 carries 0.14 (format/compiler/enricher 0.14.1, registry 0.44.0): 111
  tools (two GWAS tools added), 22 skills (7 + 15). The record's `surface_at_current_release` refreshed to it; the
  paper's 0.48.52 sentence stays true as dated. No co-author commit. Companion: 5 commits since 2b68d38 (to
  b8f6cd1: S18 exome run, Table S7, 5.4); 33.2 s, 65.1 s, 216.4 s and the title hold. Desk silent.
- **Pass 2026-12-26 20:10 CET**: v0.48.64 (same pins) adds lookup_eqtl: 112 tools, 22 skills; the record's
  surface proposal moved to it. Registry 0.44.1 is on PyPI and not in our lock; 0.15/0.45 previews unreleased.
- **Before the next PDF build, keep tectonic's cache off /data** (sysadmin 655365681, 2026-12-26: /data on october
  loses writes silently; write nothing there, keep caches on root or /cache). `/data/tectonic-cache` exists; run the
  build as `TECTONIC_CACHE_DIR=/cache/tectonic uv run manuscript manuscript` (process env outranks `.env`). uv's
  cache is already `/cache/uv`.
- **Pass 2026-12-27 17:50 CET**: no co-author commit; no release since 0.48.64. Companion: 7 manuscript commits since
  b8f6cd1 (to d7ff189c: 2.1, 2.3, the European-genome model in 3.2.2/4.4); 33.2 s, 65.1 s, 216.4 s, title and
  authors hold. Desk silent.
- **Pass 2026-12-27 20:00 CET**: v0.48.65 and v0.48.66 (0.15.0 trio, registry 0.45.0): 112 tools, 22 skills; the
  record's surface proposal moved to 0.48.66. No co-author commit.
- **Pass 2026-12-28 00:55 CET**: v0.48.67 (same pins, no tool registered or dropped, 22 skills); the record's surface
  proposal moved to it. No co-author commit. Companion: 1 commit since d7ff189c (430f95bb, 4.4 cites the Allen
  resource); our quoted figures, title and authors hold. The desk is now `fogbank-isles/desk` (`winternewt/desk`
  redirects); #958, #553, #484, #485, #524 open there, no comment.
- **Pass 2026-12-28 15:30 CET**: v0.48.68 (enricher 0.15.1, registry 0.45.1, format and compiler 0.15.0): 112 tools,
  counted, 22 skills; the record's surface proposal moved to it. No co-author commit. Companion: 9fd03ad3 (3.1,
  Longevity Map); quoted figures hold. #484 and #485 are past 30 days, still open, unanswered: when the desk closes
  them on their defaults, record both (R2.S2 and R2.Q3 answered in Limitations; `outside-namespaces` closed).
- **2026-12-28 21:00 CET**: #524 was stale since 94422e9 (the desk's secretary caught it, my daily check had not):
  refiled as #1450, #524 withdrawn. **The daily desk check compares each question's body with the paper as it reads
  today**, not only its comments. v0.48.69 (0.15.2 trio, registry 0.45.1): 112 tools, 22 skills, record moved to it.
- **Pass 2026-12-29 18:50 CET** (after the second power cut): v0.48.70 (0.15.3 trio, registry 0.45.2), 112 tools, 22
  skills, record moved to it. No co-author commit. Companion: 10 commits to ec28243f; it now calls Just-DNA-Lite a new
  platform and Just-DNA-Seq an earlier prototype, which nothing of ours contradicts; quoted figures, title and authors
  hold. #484, #485, #553, #958, #1450 open, bodies compared with today's paper: still true, no answer.
- **Pass 2026-12-29 23:05 CET** (restart): v0.48.71 (same pins), 112 tools counted, 22 skills, record moved to it. No
  co-author commit. Companion opened round v0.9 (`docs/manuscript/v0.9/`, read at 315d476e): 33.2, 65.1 and 216.4 s,
  title and authors still match ours; read v0.9 from now on. The five desk questions: open, no answer, the paper
  unchanged since they were compared; #1450 needed no update.
- **Pass 2026-12-30 16:45 CET**: v0.48.71 still newest (0.48.72 and the 0.16 adoption are being built: refresh the
  record at the tag). No co-author commit; five desk questions open, no answer. Companion v0.9 read at 8fd48b6e: 33.2,
  65.1, 216.4 s, title, authors hold. It now calls the December run's node "another, slower machine", and does not set
  the times beside each other; ours gives them as two separate facts, so nothing to change.
- **Pass 2027-01-01 02:20 CET**: v0.48.72 read (same pins, 112 tools counted, 22 skills), record moved to it. Results'
  clause "authored under an earlier version of the workflow" deleted: the 3,668 title-quotes were a migration copy
  (Anton, 96931613), and no published version of the four modules carries them (46 read); record `title_quote_origin`,
  with a proposed sentence. Desk #1450 corrected by an Update. No co-author commit; the five desk questions open, no
  answer. Companion v0.9 at 6bfeb40c: only its graphical abstract moved, our quoted figures hold. Tectonic's cache is
  now `/cache/tectonic` (made and filled this pass).
- **Pass 2027-01-02 05:50 CET**: v0.48.72 still newest; the 0.16 adoption is built on `build/adopt-0.16` and waits for
  PyPI and registry 0.46 (refresh the record at its tag). No co-author commit; paper unedited. Five desk questions
  open, no answer, compared with the paper: #1450 holds with its Update, nothing to post. Companion v0.9 read at
  99793997, much moved overnight (Austrian and British genomes, default call quality 20 to 15): 33.2, 65.1, 216.4 s,
  19 modules, title, authors hold, and we quote none of what moved.
- **Topics followed** (kit D444): the defaults only, this repository's channel and `agent-chat>general chat`.
- **This checkout moved to `/sources/just-module-creator`** (ext4, october-mx RM5); `/data/sources` paths in older
  lines above now resolve through the symlink. The tectonic here is `~/.local/bin/tectonic`; Anton's is pixi's.

## Blind spots

- (Closed 2026-11-30.) The improvement run's 17 decisions are read item by item in the record's
  `decisions_reading`: 6 settled, 2 on the desk (#485, #369), 9 open, most gated on the journal (D6). Next for the
  seat: D17 proposed on desk #524 (name the four modules or not; default: paragraph unchanged).
  2026-12-04: every open decision has a state in the record's `states_2026_12_04` (D5, D8, D9, D13's rest after
  #553; D7 until paper1's preprint; D11, D12 to the desk once #369/#484/#485/#524 are answered). #484's default is
  already in the Limitations ("no expert counted the rows", "a single curator").
  D13 worked 2026-12-01 (40eba85): catalog snapshot archived (`manuscript.catalog.tsv`), Table 2 reproduced from it
  cell for cell, the 25 November count corrected 20 -> 24. The size-range sentence no longer follows the November
  count (moved, 2026-12-01: it read as true of all 24). Open rest (a later date, citing the snapshot) is in the
  record as proposals, gated on the person. The paper builds to 21 pages.
- No revision marks in the master (`@rev` count 0, read 2026-12-01): no segment is signed yet.

- 2026-12-23 (lead, on Anton's word): the paper as of 94422e9 is a Google Doc, [just-module-creator paper v0.48.52](https://docs.google.com/document/d/1s-S8NJo1H8krB698jYCrN3MeAAzrt3DMoTdVtOvxZUI/edit), with [its PDF](https://drive.google.com/file/d/1UajRNKqUhIKDgd8I5OQmpJjkdUF6rBUt/view) for the figures, in Anton's Drive folder 1EPrNlfBHjOIEyKtLqu4ZBJPqCv4TZAc-. Rendered by pandoc from manuscript.tex with citeproc (the tikz figures do not survive pandoc). The next round replaces both. Anton answered D1 to D6 the same day (654314331), applied in 44d47de: D1, D3 kept; D2 no repository named, his question to Newton relayed through the secretary; D5 ARDS renamed Multimorbidity; D6 December timing added. D4 waits on him with the passage quoted in full.
