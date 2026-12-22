# `provision_mb` says `0` for a 15 GB lane the machine does not hold

Reference example for **F311**, measured on plugin 0.48.51, 2026-12-22 05:15-05:30Z, through the
installed copy over stdio against the polygon (`target="test"`).

## The claim under test

`CacheLaneRow.provision_lanes` is *"The lanes provisioning this one would pull **here**, itself
included (registry 0.32); empty when not stated"*, and `provision_mb` is *"What provisioning it
would cost **here**, in MB … `approx_mb` summed over `provision_lanes`. Null when not stated,
**which is not free**."*

Both are passed through from the registry's per-lane answer, in `tools/proxy.py`:

```python
provision_lanes=list(getattr(far, "provision_lanes", None) or []) if far is not None else [],
provision_mb=getattr(far, "provision_mb", None) if far is not None else None,
```

and `registry_caches` *"Costs one anonymous request and no credential"* — so the instance is never
told which lanes this machine holds.

## The two machine states

One `registry_caches(target="test")` call each, same installed 0.48.51, the second with
`JUST_DNA_PIPELINES_CACHE_DIR` pointed at an empty scratch directory and every per-lane
`JUST_DNA_*_CACHE` override cleared:

| | this machine | emptied |
|---|---|---|
| `local_count` | 19 | **0** |
| `remote_count` | 18 | 18 |
| `unreachable` | `["ensembl_rsid_index"]` | `["ensembl_rsid_index", "ipd_imgt_hla"]` |
| `release_differs` | `pharmvar, strchive, mitomap, mitomap_miss` | `[]` |
| note | "holds 19 of 20 lanes" | "holds 0 of 20 lanes" |

So the row as a whole *is* local-aware, and correctly so: `unreachable` grows by the lane only
this machine held, and `release_differs` empties because there is nothing here to compare.

Against that, the two provisioning fields do not move at all:

| lane | this machine | emptied |
|---|---|---|
| `ensembl` (`approx_mb: 15000`, `remote: present`, `pullable`) | `provision_lanes: []`, `provision_mb: 0` | `provision_lanes: []`, **`provision_mb: 0`** |
| `ensembl_rsid_index` (`approx_mb: 6100`, `remote: absent`, `buildable`) | `["ensembl_rsid_index"]`, `6100` | `["ensembl_rsid_index"]`, `6100` |

## What it costs the author

A laptop seat holding no lanes — the case the tool's own description is written for, *"a registry
that holds them can answer instead, which is what makes a laptop a usable authoring seat"* — reads
`provision_mb: 0` for `ensembl` beside `approx_mb: 15000`. `0` is not the documented not-stated
value: the model reserves `null` for that and says in as many words that it *"is not free"*.

## Two readings, and why this is reported rather than patched

- **Ours**: the description promises a reading of this machine for a field that is passed through
  from an answer with no knowledge of it. Then the fix is the wording, and `approx_mb` is the number
  an author should size against.
- **Upstream's**: the registry may mean something narrower — the lanes provisioning would pull
  *because it will not serve them* — under which `ensembl: 0` is right (it serves that lane) and
  `ensembl_rsid_index: 6100` is right (neither side has it). Then the name and our wording are both
  wrong rather than the value.

Nothing here says a number is wrong. What is wrong is that one wording covers both readings, and
the one we publish is the one an author cannot act on.
