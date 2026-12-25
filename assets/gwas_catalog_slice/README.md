# A slice of the GWAS Catalog's 2026-11-19 release, copied from just-dna-format

`parquet_associations.json`, `genomic-contexts.json` and `gwas-catalog-ancestry.tsv` are copied unchanged from
just-dna-format's `assets/gwas_catalog_slice/` at commit `3553ff68` of its `0.14` branch, the commit the RM185
preview branch pins (2026-12-25). Upstream keeps them to test its `gwas_catalog` lane reader: ten associations of
the experimental parquet export (HFE's rs1800562 among them, one nine-SNP haplotype, one SNP interaction, one link
naming a bare position), their Ensembl and NCBI genomic contexts, and the ancestry rows of their studies.

`tests/test_gwas_014.py` lays them out as an EBI release folder and builds the lane with upstream's own builder
(`gwas_catalog_build.build_snapshot`), so `draft_from_gwas` reads a real lane through its `lane` argument. Copy
them again from the tag the adoption installs once 0.14 is released.
