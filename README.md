# Protein Fitness Validator

**Status: design stage.** No assay has been chosen yet and no
comparison has been run in this repository yet. This file records the
question and the selection criteria the first version will follow, and
it will be replaced by the full plain-language README (question, data,
command, results, limitations) once the first comparison runs end to
end.

Design documents prepared so far: `docs/DATASET_CANDIDATES.md`,
`docs/DATASET_SELECTION.md`, `docs/DESIGN_NOTE.md`,
`docs/ASSAY_SHORTLIST.md`, `docs/ASSAY_FORMAT.md`,
`docs/PREDICTOR_SOURCES.md`, `docs/METRICS.md`, `docs/DECISION.md`
and `docs/FAILURE_GUIDE.md`, plus the tested input checkers in
`scripts/` (`check_assay_csv.py`, `summarize_assay.py`). No assay
has been downloaded into this repository and no comparison has run.

Scripts prepared so far (all tested, none run on real assay data yet):
`scripts/check_assay_csv.py`, `scripts/summarize_assay.py`,
`scripts/classify_mutants.py`, `scripts/summarize_by_kind.py`,
`scripts/check_metric_rows.py`, `scripts/summarize_metrics.py` and
`scripts/freeze_block.py`.

## Question

Against a few measured ProteinGym assays, where do pre-trained
protein predictors agree or disagree with measured mutations, and
when should their predictions not be trusted?

## How the assays will be chosen

- A few measured assays from ProteinGym with a stable public
  reference (accession or DOI) that can be cited.
- Variety of failure-relevant kinds where available (insertions,
  disorder, complexes), documented before any comparison is run.
- The chosen assays, with their source references, recorded in this
  repository before comparison code is built around them.

## Planned approach

- Pre-trained predictors only (protein language models, AlphaFold and
  similar). No large model is trained from scratch here.
- Measured mutations compared with predictions by a single
  reproducible command, with tests before anything is presented as a
  result.
- A guide to where each model fails, with the measured evidence next
  to each claim.

## Limitations

- No assay has been selected and no comparison has been run yet.
  Nothing in this repository is a result.
- Agreement on these assays does not generalise to unmeasured
  proteins or mutation kinds outside the chosen set.
