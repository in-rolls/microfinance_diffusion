# Months, not centrality: exposure time in "The Diffusion of Microfinance"

Banerjee, Chandrasekhar, Duflo and Jackson, "The Diffusion of Microfinance,"
*Science* 341 (2013), [doi:10.1126/science.1236498](https://doi.org/10.1126/science.1236498),
find that two new network measures, communication and diffusion centrality,
predict village microfinance take-up better than standard centrality measures.
Both new measures are computed over each village's own months of exposure to
the lender; the standard ones are not. Compared at equal elapsed time, using
the authors' panel, the new measures do not predict take-up, and standard
measures given the same information about time predict about as well.

The write-up is [ms/note.tex](ms/note.tex). Every table in `tabs/` is written by
`scripts/04_tables.R` with kableExtra, and every number in the text is a macro
in `tabs/macros.tex`; nothing in the manuscript is typed by hand.

## Layout

| Path | Contents |
|---|---|
| `R/data.R` | Village list, months of exposure, loaders for the authors' files |
| `R/centrality.R` | Diffusion and eigenvector centrality |
| `R/simulate.R` | Communication centrality, ported from the authors' `diffusion_model.m` |
| `R/models.R` | OLS with HC1/HC3 errors, leave-one-out error, single-village sensitivity |
| `R/paper.R` | Number formats, kableExtra tables, macros, figure theme |
| `scripts/00_config.R` | Paths, data checksum, horizons, seeds, figure sizes |
| `scripts/01_prepare_data.R` | Downloads and verifies the package; leaders' centralities |
| `scripts/02_estimate.R` | Simulation (checkpointed), regressions, panel test, placebo → `data/derived/` |
| `scripts/03_figures.R` | `figs/exposure`, `figs/panel` (PDF and PNG) |
| `scripts/04_tables.R` | `tabs/*.tex` and `tabs/macros.tex` |
| `tests/testthat/` | Table 3 reproduction, series against the authors', alignment, macros |
| `ms/note.tex` | The note |
| `notes/audits/` | Independent audits by Codex CLI and agy, and what changed in response |

## Running it

```
make restore     # renv
make analysis    # ~15 minutes the first time; the simulation is checkpointed
make manuscript  # xelatex
make check       # analysis, manuscript, lint, tests
```

## Data

The replication package (datav4.0) is CC0 (Harvard Dataverse
doi:10.7910/DVN/U3BIHX). Dataverse serves it only after a guestbook form, so
`scripts/01_prepare_data.R` fetches the copy on Jackson's website, which matches
the Dataverse file's listed size, and checks its SHA-256. Stanford's server
refuses GitHub's runners, so CI downloads an unmodified copy attached to this
repository's `data-v4.0` release. The raw files are not committed (the archive
unpacks to 1.9 GB).

## Sources for the literature section

Checked against the text: Omodei and Arenas (horizon and controls, their
Table I) and the 2019 *REStud* seeding experiment (8.1, 6.9 and 11.7 calls).
Checked against an abstract or slides only: Bramoullé and Genicot (RePEc
abstract) and Akbarpour, Malladi and Saberi (seminar slides; the AER text was
not accessible).
