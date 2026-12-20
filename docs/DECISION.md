# Decision proposal — first assays and predictor route (pending owner decision)

Status: proposal written for the project owner's decision. No assay
has been chosen and nothing has been downloaded yet.

## Proposal

1. **Assays:** start with the two smallest verified single-assay
   archives, `GLPA_HUMAN_Elazar_2016.pgdata` (89,384 bytes as
   listed) and `VRPI_BPT7_Tsuboyama_2023_2WNM.pgdata` (103,246
   bytes), from ASSAY_SHORTLIST.md.
2. **Predictor scores:** extract only those assays' rows from the
   pre-computed zero-shot bundle if the download step confirms
   that is possible per assay; otherwise record the fallback
   (one named predictor run locally with its version) in
   DATASET_SELECTION.md before comparing. The full tens-of-GB
   bundle is not taken whole (PREDICTOR_SOURCES.md).
3. **Metrics fixed in advance:** Spearman per assay and per
   mutation kind, always with counts (METRICS.md).

## Why this order

Measured data first and tiny, predictors second and named, metrics
already written down. If any step disappoints, the report says so
at that step instead of quietly changing the question.
