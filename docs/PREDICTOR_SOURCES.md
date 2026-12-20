# Predictor score sources — routes and their sizes

Status: routes recorded for the owner's decision. Nothing has been
downloaded and no predictor has been run yet.

## Verified routes

- **Measured assays, one at a time:** ProteinGym 2.0 publishes
  single-assay `.pgdata` archives individually on Hugging Face
  (211 files; the smallest are under 150 KB — see
  ASSAY_SHORTLIST.md). This is the small first-run route.
- **Pre-computed zero-shot predictor scores:** ProteinGym also
  publishes the baseline models' scores as large bundles from
  marks.hms.harvard.edu (the substitutions bundle is tens of GB
  unzipped, size varying by version). Complete for every assay,
  but far too big to take whole for the first comparison.
- **Run one predictor locally:** possible later for a chosen assay,
  but it turns the first run into model setup work; kept as a
  later step, not the starting point.

## Open question for the first run

At the download step, record which route supplied the scores for
the chosen assay: either the single assay's rows extracted from
the pre-computed bundle (keeping only that assay), or a locally
run predictor named with its version. The chosen route, file and
size are written in DATASET_SELECTION.md before any comparison;
the full bundle is never taken just because it exists.

## How this was verified

- ProteinGym download documentation and bundle listings (measured
  archives per assay; zero-shot score bundles with source-reported
  sizes of tens of GB), and the Hugging Face per-assay listing;
  checked 2026-12-16. Exact files and sizes are re-confirmed at
  the download step.
