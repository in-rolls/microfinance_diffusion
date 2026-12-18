# Exposure time in "The Diffusion of Microfinance"

Banerjee, Chandrasekhar, Duflo and Jackson, "The Diffusion of Microfinance,"
*Science* 341 (2013), [doi:10.1126/science.1236498](https://doi.org/10.1126/science.1236498),
find that two new network measures, communication and diffusion centrality,
predict village microfinance take-up better than standard centrality measures.
Both new measures are computed over each village's own months of exposure to
the lender; none of the standard ones are. This repository shows that once
every village gets the same horizon, the new measures predict nothing, and a
standard measure plus exposure does better than either.

The write-up is [notes/note.md](notes/note.md).

## Findings

1. **Reproduction.** Table 3 reproduces to the third decimal from the authors'
   file: communication 0.766 (0.335), R² 0.406; diffusion 0.022 (0.007),
   R² 0.442.
2. **The new measures embed exposure.** The horizon T (trimesters since entry)
   explains 82% of the variance in leaders' log communication centrality and
   85% in log diffusion centrality.
3. **At a common horizon they predict nothing.** Communication centrality at
   T = 6 for every village: -0.34 (0.84), R² 0.271 against 0.267 for controls
   alone. Diffusion centrality at any common T from 2 to 10: p = 0.39 to 0.47.
4. **A standard measure plus exposure wins.** Eigenvector centrality plus
   trimesters of exposure: R² 0.458, against 0.406 and 0.442 for the two new
   measures.
5. **Placebo.** Random households in place of leaders: 44% of 2,000 draws are
   significant at 5%; the real leaders' t (3.02) sits at the 94th percentile.
6. **What survives.** Leaders' centrality relative to their own village's mean
   is worth about 2 points of take-up per SD (mean 18.5%), against 3.5 to 3.9
   in the paper's specification.

## How the reconstruction was checked

Each step that rebuilds an authors' series is checked against that series
before anything is built on it:

| Series | Rebuilt from | Agreement with authors' file |
|---|---|---|
| Diffusion centrality, own T | Household networks, q = 1/λ₁, T = ceil(months/4) + 1 | r = 1.00000, largest gap 0.0005 |
| Eigenvector centrality | Same networks, unit-length leading eigenvector | exact |
| Communication centrality, own T | Python port of `GMMDiffusion/diffusion_model.m`, one seed household, 1,000 runs | r = 0.9997, largest gap 0.003 |

Monte Carlo noise in the common-horizon communication series: a second seed
correlates 0.9996 with the first at T = 6 and moves its coefficient from -0.34
to -0.30.

Months of exposure per village come from `TMonths` in the authors'
`GMMDiffusion/Main_models_1_3.m`; the Stata files do not carry it.

## Layout

| Path | Contents |
|---|---|
| `scripts/download.py` | Fetches the authors' package, checks SHA-256, extracts the files used |
| `scripts/centralities.py` | Diffusion (own T, T = 1..11) and eigenvector centrality → `tabs/centrality_check.md` |
| `scripts/communication.py` | Simulated communication centrality (own T, T = 2..10) → `tabs/communication_check.md` |
| `scripts/regressions.py` | Every regression and number in the note, beside the note's value → `tabs/regressions.md` |
| `scripts/placebo.py` | Random-seed placebo → `tabs/placebo.md` |
| `scripts/figure.py` | `figs/figure1.png` |
| `data/derived/` | Village-level series the scripts produce |
| `notes/note.md` | The comment-length note |

## Running it

```
uv sync
make data       # ~16 MB download
make analysis   # ~5 minutes, almost all in communication.py
make lint
```

## Data

The replication package (datav4.0) is CC0. Harvard Dataverse
(doi:10.7910/DVN/U3BIHX) serves it only after a guestbook form, so
`download.py` fetches the copy on Jackson's website, which matches the
Dataverse file's listed size (16,037,457 bytes). The raw files are not
committed (the full archive unpacks to 1.9 GB).

## Not re-checked here

The note's "Is this new?" section (Omodei and Arenas; Akbarpour, Malladi and
Saberi; Bramoullé and Genicot; the 2019 *REStud* seeding experiment) and its
statement about the NBER working paper's eigenvector normalization are carried
over from an earlier session and have not been verified in this repository.
