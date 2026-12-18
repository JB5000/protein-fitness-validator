# Design note (one page)

## Input

A few measured ProteinGym assays (chosen and recorded in
DATASET_CANDIDATES.md), each with measured mutation effects.

## Processing

- Run pre-trained predictors only (protein language models,
  AlphaFold-class models and similar). Nothing is trained from
  scratch in this project.
- Compare each predictor's scores with the measured effects, assay
  by assay, by a single reproducible command.

## Output

- A failure guide: where each model agrees with measurement and
  where it does not — insertions, disorder, complexes — with the
  measured evidence next to every claim, and a clear statement of
  when not to trust a prediction.

## Non-goals for the first version

- No new model training and no claim beyond the chosen assays.
