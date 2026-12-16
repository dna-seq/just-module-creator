# `paper_citations` cannot tell 21 citing papers from 3,972

A reference example from the tester seat, 2026-12-16 00:50-00:53Z, plugin 0.48.39, host MCP, live Semantic
Scholar and OpenAlex, unattended. The subject is the paper that named HFE: Feder et al. 1996, PMID 8696333,
identity read back with `lookup_citation` ("A novel MHC class I-like gene is mutated in patients with hereditary
haemochromatosis.", Nature genetics, 1996). It is the evidence behind the `hfe_hemochromatosis` reference example's
C282Y row.

## What the tool claims

From `paper_citations`' description:

1. *"This is how you ask **whether a finding was replicated** … One paper reporting an association and forty papers
   reporting it are different evidence, and no other call here distinguishes them."*
2. *"**Its size is set by the corpus, not by you.** A well-cited paper has thousands of citing works, and a traversal
   follows whatever is there."* `find-evidence` repeats it: *"`paper_citations` follows a citation graph as large as
   the paper is cited"*.
3. *"A rate limit or outage comes back as `results=null`, never an empty list."*

## Each call, in order

| call | result |
|---|---|
| `paper_citations(pmid="8696333")` | 20 papers, every one from 2026; `sources[0].results: 20`. No total, no flag that the list was cut |
| `paper_citations(pmid="8696333", limit=1000)` | 1,000 papers, years 2010-2026 (816 with a PMID); `results: 1000`. Still cut, still no sign of it. The answer is 1.5 MB, over the host's result ceiling: the host saved it to a file instead of showing it |
| `literature_search(query=<the title>, sources=["semanticscholar"])` | `results: null`, `HTTP 429`, `rate_limited: true`, with the "UNCHECKED, not empty" warning (claim 3 holds) |
| `literature_search(query=<the title>, sources=["openalex"])` | first hit PMID 8696333, **`citation_count: 3972`** |
| `paper_citations(pmid="8696333", limit=1001)` | `papers: []`, `results: null`, `reason: "HTTP 400"`, `rate_limited: false` |

## What it broke on

- **Claim 1.** The only number the result carries is `results`, and it is `min(limit, citing works)`. A paper cited
  21 times and one cited 3,972 times both answer `results: 20` at the default. Nothing in the result (`papers`,
  `sources`, `withheld`) says the list was cut. And another call does give the count: `literature_search` through
  OpenAlex returns the subject paper's own `citation_count`.
- **Claim 2.** The size is set by the caller: one request, `limit` passed through to Semantic Scholar
  (`discovery.Discovery.citations`), no paging, and nothing past the 1,000 Semantic Scholar allows in one page. The
  cost of the call is the size of its answer (1.5 MB at 1,000, abstracts included), not a traversal.
- **Smaller.** `limit=1001` is refused by Semantic Scholar with 400 and reported as "the source could not answer",
  so it reads like an outage. The limit is known before any request is sent. The tool's own comment on `direction`
  makes the same point: *"answering 'you are offline' to a call that could never have succeeded sends the caller to
  fix the wrong thing"*.

## Recheck

Repeat the first, fourth and fifth calls. It holds fixed when the default call says the list stops at the limit, or
gives the paper's own total. Read the description's claims 1 and 2 against what the call does then.
