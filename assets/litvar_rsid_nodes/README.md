# LitVar2 answers for four rsIDs

Recorded LitVar2 responses, copied from just-dna-format's `assets/litvar_slice/` at tag `v0.11.0` (the release
`pyproject.toml` installs), so `lookup_variant(allele_ids=true)` is tested on the shapes the service sends. Upstream
recorded them on 2026-09-12; `index.json` maps each request URL to its file, as upstream's index does, cut to these
files.

- `rs146519482` (HFE E168Q): the position node lists two ClinGen allele ids, `CA354214` and `CA346923`. The
  multi-ALT case.
- `rs1800562` (HFE C282Y): one id, `CA113795`. Its node also carries `data_clinical_significance`, the position's
  labels, which the tool must not pass on as an allele's.
- `rs9366637`: a position node with no `clingen_ids` at all. LitVar indexes it and lists none.
- `rs776994377`: autocomplete answers an empty list. LitVar holds no node for it.
