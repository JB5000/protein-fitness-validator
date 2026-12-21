# Assay file format — verified on the smallest archive

Status: verified by downloading the smallest shortlisted archive
for inspection (89,384 bytes, matching the Hugging Face listing).
The inspection copy is not part of this repository; the freeze
step repeats the check on the chosen assay and records it.

## Observed structure

`GLPA_HUMAN_Elazar_2016.pgdata` is a zip archive containing:

- `dataset.pgdata` — a nested zip with `assays/` (one CSV per
  assay), `sequences/` (one FASTA per assay), `structures/` (PDB)
  and `msas/` (A3M alignments, including a ColabFold variant);
- `slices.json` — cross-validation slices (`kfold`, 5 splits).

## Assay CSV (verified columns)

| Column | Meaning |
| --- | --- |
| `sequence` | Full protein sequence for that row's mutant |
| `DMS Score` | Measured deep-mutational-scanning score |
| `DMS Score Bin` | Binned version of the measured score |
| `mutant` | Mutation label, e.g. `A101C` |

The verified file carries 245 data rows under a
`>GLPA_HUMAN_Elazar_2016` FASTA header. Other assays in the same
listing ship the same inner layout; the freeze record states the
columns and row count of the chosen assay as downloaded, rather
than assuming this file's numbers carry over.
