# LitVar2's node listing for one gene

`gene_HFE.txt` is LitVar2's answer to `variant/search/gene/HFE`, copied from just-dna-format's
`assets/litvar_slice/` at tag `v0.12.1` (the release `pyproject.toml` installs; upstream committed it on
2026-09-01). The endpoint serves Python `repr()` lines rather than JSON; upstream's `parse_repr_lines` reads them.
`index.json` maps the request URL to the file, as upstream's index does.

It holds 588 nodes at four tiers (298 `mention`, 220 `rsid`, 69 `clingen`, one `gene`), every one with a stated
paper count, and 299 with neither an rsID nor a ClinGen allele id. `lookup_litvar_gene` is tested on it
(`tests/test_litvar_gene.py`).
