# Metrics for the first comparison (draft definitions)

Status: definitions draft, written before any comparison runs, so
the numbers cannot be chosen after seeing the results. No assay has
been downloaded yet.

## Per-assay agreement

- **Spearman correlation** between predicted scores and measured
  scores for one assay: the headline number, because it does not
  assume either scale is linear.
- Reported with the number of scored mutations behind it; a
  correlation without its count is not printed.

## Where models fail

- The same Spearman correlation split by mutation kind recorded in
  the assay (for example substitutions versus insertions/deletions,
  where the assay records them separately).
- Each split is printed with its own count and is only interpreted
  when that count is large enough to state; otherwise it is marked
  "too few to read" instead of being quietly dropped.

## What is never claimed

- No overall ranking of predictors from one or two assays.
- No claim about mutation kinds an assay does not contain.
- Missing predictions are counted and shown as missing, never
  treated as agreement.

## Output shape

One row per assay and predictor: assay, predictor, Spearman value,
mutation count, prediction coverage, and the failure-guide note
that the numbers support. The failure guide (where each model
fails and when not to trust it) is written from these rows only.
