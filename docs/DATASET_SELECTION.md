# Dataset selection protocol

Status: no assay has been chosen yet. This document fixes how the
first few measured assays will be chosen, so the choice is auditable
before any comparison code is written around it.

## Selection criteria

The first assays only enter when all of these hold:

- Measured fitness data from ProteinGym with a stable public
  reference (accession or DOI) that can be cited.
- Mutation kinds recorded per assay (substitutions, insertions or
  other), including whether disorder or complex contexts appear.
- Small enough to compare end to end first: a few assays, documented
  download sizes.

## Record for each assay chosen

For every assay, record here before using it:

| Field | What to write |
| --- | --- |
| Assay reference | ProteinGym assay identifier and source reference, with link |
| Protein context | Protein, organism, and complex or disorder notes |
| Mutation kinds | Which kinds of mutations were measured |
| Size | Number of measured variants and approximate download size |
| Decision | First subset, reserve, or out, with the reason |

## Next step after this protocol

Fill one record per candidate assay from the actual public records,
choose the first few, and only then build the minimal comparison
(pre-trained predictors against measured mutations) around them.
