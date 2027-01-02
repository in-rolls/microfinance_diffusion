# Whom Should a Lender Tell First?

The [note](ms/note.pdf) asks two questions about spreading news of a loan.

**What do the new scores add?** Across 43 villages, neither score improves
prediction of enrollment once I account for time since entry separately and
give news the same number of rounds to travel everywhere (two through ten).
I leave out one village at a time and refit only the regression. Within
villages, I simulate whom to tell using the authors' model. After five rounds,
the five households with the highest diffusion scores reach 137 households
on average. The five with the most direct contacts reach 140.

**What is a map of social ties worth?** In the same simulation, five random
introductions reach 102 households and eleven reach 140. Saving six visits
would cover a $1,576 full network survey for a single campaign only if each
visit cost about $263 or more. The survey budget comes from a separate study.
The savings are simulated.

Banerjee, Chandrasekhar, Duflo and Jackson, "The Diffusion of Microfinance,"
*Science* 341 (2013), [doi:10.1126/science.1236498](https://doi.org/10.1126/science.1236498),
find that two new network measures, communication and diffusion centrality,
predict village microfinance take-up better than standard centrality measures.
Both new measures are computed over each village's own months of exposure to
the lender; the standard ones are not. Comparing villages in the same
reported period gives little evidence that the new measures predict take-up.
The panel rate differs from the cross-sectional non-leader rate, and the
last period can be partial. The appendix repeats the comparison with
villages observed for the full period. Standard measures given the same
information about time predict about as well in the cross-section.

The write-up is [ms/note.tex](ms/note.tex). Every table in `tabs/` is written by
`scripts/04_tables.R` with kableExtra, and estimates in the text come from macros
in `tabs/macros.tex`. The related work section reports figures from the cited studies.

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
| `scripts/02_outreach.R` | Simulated reach and enrollment by initial contacts and deadline → `data/derived/outreach.csv` |
| `scripts/03_figures.R` | `figs/exposure`, `figs/panel` (PDF and PNG) |
| `scripts/04_tables.R` | `tabs/*.tex` and `tabs/macros.tex` |
| `tests/testthat/` | Table 3 reproduction, series against the authors', alignment, macros |
| `ms/note.tex` | The note |
| Sources | [Article](https://doi.org/10.1126/science.1236498) · [Supplement, Table S7, p. 18](https://web.stanford.edu/~arungc/BCDJ.SM.pdf#page=18) · [Data and code](https://doi.org/10.7910/DVN/U3BIHX) |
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
