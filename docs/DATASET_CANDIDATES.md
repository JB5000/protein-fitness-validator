# Dataset candidates — measured ProteinGym assays

Status: candidate shortlist for the first assays. No assay has been
chosen yet and nothing has been downloaded. The choice below is
presented for the project owner's decision.

## Routes verified

- ProteinGym per-assay archives: single-assay `.pgdata` files are
  published individually (for example
  `A0A192B1T2_9HIV1_Haddox_2018.pgdata` in the ProteinGym 2.0
  Hugging Face dataset), so one small assay can be taken without the
  full benchmark.
- Full benchmark bundles also exist (substitutions and indels
  archives from marks.hms.harvard.edu, source-reported at roughly
  867 MB to 1.1 GB unzipped for substitutions and about 200 MB for
  indels). Those are reserve routes, too big for the first end-to-end
  run.

## Decision proposed

Start with one or two single-assay `.pgdata` archives chosen for
small size and interesting mutation kinds, record each assay's
reference, protein context and mutation kinds in
DATASET_SELECTION.md, and only then run the first comparison. The
exact assay IDs are fixed after the owner decides on this proposal.

## How this was verified

- ProteinGym README download routes and bundle sizes, and the
  per-assay archive listing of ProteinGym 2.0, checked 2026-12-16.
  Exact assay sizes are confirmed at the download step; they are not
  guessed here.
