# Failure guide template — where each predictor fails, from the metric rows only

Status: template fixed before any comparison runs. The guide is
written from the per-assay metric rows defined in METRICS.md;
nothing enters the guide that those rows do not support.

## Template

**Assay:** `<assay id, predictor, mutation count, coverage>`
(source rows attached)

**Where it agrees:** `<mutation kinds with a readable Spearman
value and its count>`

**Where it fails:** `<mutation kinds with low or negative
agreement, with counts; kinds with too few mutations are marked
"too few to read">`

**When not to trust it:** `<the concrete conditions from the
rows above: mutation kinds, coverage gaps, missing predictions
counted as missing>`

**What this assay cannot say:** `<mutation kinds or protein
contexts the assay does not contain>`

## Rules

- One guide section per assay and predictor pair; no overall
  ranking across predictors is drawn from one or two assays.
- Every sentence in "where it fails" cites its metric row;
  disagreement without a count behind it is not written.
- Missing predictions are reported as missing in the coverage
  field, never treated as agreement or disagreement.
