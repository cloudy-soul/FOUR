# Orphadata prototype sample

Reviewed 2027-01-02. Local development only. Release, acquisition date,
original URL, redistribution terms and approval for formal project use
remain unverified. Keep both files out of Git. See [checksums](DATA_VERSIONS.md).

The local importer uses the first ten usable disorders in en_product4.xml,
retains ORPHA codes, names and distinct HPO identifiers, and skips profiles
without any of these fields. Frequencies and evidence are absent from this
sample. No patient records are included. Source-order selection can bias
coverage, and small profiles may score disproportionately well under Jaccard.

The regression runner samples terms from the candidate catalogue itself.
There is no independent test split. Do not use its scores to infer clinical
accuracy. Before formal experiments, record source provenance, permissions,
completeness, excluded-row counts and a frozen split for the approved release.
