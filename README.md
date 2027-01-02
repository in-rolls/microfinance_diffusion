# Whom Should a Lender Tell First?

Suppose you want to spread the word about a new loan but can visit only five
households in each village. One sensible answer is to visit the five best-connected
households. But how do you tell who they are?

In [*The Diffusion of Microfinance*](https://doi.org/10.1126/science.1236498)
(*Science*, 2013), Banerjee, Chandrasekhar, Duflo and Jackson studied 43
villages in Karnataka, India. **The study was observational.** The lender
chose which local leaders to invite. The authors asked whether more of the
other households enrolled in villages where the leaders were better connected.

They found that two new measures of connectedness predicted enrollment better
than six standard measures. [My note](ms/note.pdf) asks how much of that
advantage comes from knowing **when the lender arrived**.

## What does time have to do with connectedness?

Imagine telling just one person, say a teacher, about the loan.

- **Communication centrality** asks what share of the other households would
  join, on average, as word spreads in the authors' model.
- **Diffusion centrality** counts how many times the news would reach someone
  on average. A shopkeeper who hears it from three friends counts three times.

By the time the researchers measured enrollment, the lender had been in some
villages for just two months and in others for nearly three years. The authors
quite reasonably allow more rounds for news to spread where the lender arrived
earlier. So the same teacher with the same friends can earn a higher score
simply because the lender arrived earlier. None of the six standard measures
gets that information.

The number of rounds alone explains 82% of the variation across villages in
leaders' average communication centrality and 85% in their average diffusion
centrality, with rounds and scores measured on a log scale. Villagers also
had more time to enroll where the lender arrived earlier.

## If I know who knows whom, what do the new measures buy me?

**Predicting enrollment across villages.** I leave out one village at a time
and predict its enrollment rate using time since the lender arrived and five
village characteristics. I then give news six rounds to travel everywhere
and add each measure separately. Smaller errors mean better predictions.

| What I use to predict enrollment | Root mean squared error (percentage points) |
|---|---:|
| Time and village characteristics | 7.94 |
| Same, plus communication centrality | 8.16 |
| Same, plus diffusion centrality | 8.03 |

Neither measure improves the prediction at any common number of rounds from
two through ten. Standard measures do about as well once they get the same
information about time. I refit the regression each time, keeping the authors'
simulation parameters estimated from all 43 villages.

There is still something to the original intuition. Where leaders were better
connected relative to others in their own village, enrollment tended to be
higher. A rise of one standard deviation in leaders' diffusion centrality
relative to the village average corresponded to 2.2 percentage points more
enrollment, against an average of 18.5%. The evidence weakens when I leave
out certain villages.

**Choosing five households within a village.** A score could still help pick
messengers even if it adds little to predictions across villages. The lender
didn't run that experiment. I simulated it using the authors' estimated model.

| Whom I tell first | Average households reached after five rounds |
|---|---:|
| Five with the highest diffusion centrality | 137 |
| Five with the most direct contacts | 140 |
| Five chosen at random | 102 |
| Ten chosen at random | 136 |
| Eleven chosen at random | 140 |

Reach includes the households I tell first. It counts each household once,
whether or not it enrolls.

## If I don't know who knows whom, what is it worth finding out?

Eleven random visits reach about as many households as five visits to the
households with the most direct contacts. So a map of social ties
could save six visits per village. In [another study](https://web.stanford.edu/~arungc/BCMP.pdf#page=21),
J-PAL South Asia budgeted $1,576 per village for a full network survey.
For a one-time campaign, each visit would have to cost about **$263**
(1,576 divided by six) for those savings to pay for the survey.

## Reproducing the note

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
