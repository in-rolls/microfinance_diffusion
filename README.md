# Exposure time in "The Diffusion of Microfinance"

Banerjee, Chandrasekhar, Duflo and Jackson, "The Diffusion of Microfinance,"
*Science* 341 (2013), [doi:10.1126/science.1236498](https://doi.org/10.1126/science.1236498),
find that two new network measures, communication and diffusion centrality,
predict village microfinance take-up better than standard centrality measures.
Both new measures are computed over each village's own months of exposure to
the lender; the standard ones are not. This repository shows that compared at
equal elapsed time, the new measures do not predict take-up, and that standard
measures given the same information about time predict about as well.

The write-up is [notes/note.md](notes/note.md).

## Findings

1. **Reproduction.** Table 3 reproduces to the third decimal from the authors'
   file: communication 0.766 (0.335), R² 0.406; diffusion 0.022 (0.007),
   R² 0.442.
2. **The new measures embed exposure.** The horizon T (trimesters since entry)
   explains 82% of the variance in leaders' log communication centrality and
   85% in log diffusion centrality.
3. **At equal elapsed time they predict nothing.** In the authors' panel,
   take-up after trimester t (t = 1 to 5) against centrality over the matching
   horizon: communication p = 0.31 to 0.80, diffusion p = 0.36 to 0.63.
4. **No better than standard measures.** In the cross-section, diffusion
   centrality and betweenness centrality predict equally well out of sample
   (leave-one-out error 7.73 points each); eigenvector plus exposure ties
   diffusion centrality on adjusted R² (0.350 vs 0.349).
5. **What survives, weakly.** Leaders' centrality relative to their village is
   worth about 2 points of take-up per SD (mean 18.5%); p is about 0.02 with
   HC1 errors but 0.05 to 0.10 with HC3 errors or after dropping one village.
   Village 20 is influential for almost every estimate, the paper's included.

## How the reconstruction was checked

| Series | Rebuilt from | Agreement with authors' file |
|---|---|---|
| Diffusion centrality, own T | Household networks, q = 1/λ₁, T = ceil(months/4) + 1 | r = 1.00000, largest gap 0.0005 |
| Eigenvector centrality | Same networks, unit-length leading eigenvector | exact |
| Communication centrality, own T | Python port of `GMMDiffusion/diffusion_model.m`, one seed household, seed's own take-up excluded, 1,000 runs, two random seeds | r = 0.9997, mean gap -0.0001, 20/43 villages above |

Months of exposure per village come from `TMonths` in the authors'
`GMMDiffusion/Main_models_1_3.m`. In `panel.dta`, each village's last observed
trimester equals ceil(months/4) for all 43 villages, which independently checks
the alignment.

Codex CLI and agy each audited the repository independently; their reports,
their code and what changed in response are in [notes/audits](notes/audits/).

## Layout

| Path | Contents |
|---|---|
| `scripts/download.py` | Fetches the authors' package, checks SHA-256, extracts the files used |
| `scripts/centralities.py` | Diffusion (T = 1..11, own T, relative to village mean) and eigenvector centrality → `tabs/centrality_check.md` |
| `scripts/communication.py` | Simulated communication centrality, two seeds → `tabs/communication_check.md` |
| `scripts/regressions.py` | Cross-sectional regressions, sensitivity (HC3, leave-one-village-out) and every number in the text → `tabs/regressions.md` |
| `scripts/panel.py` | Matched-horizon test on `panel.dta` → `tabs/panel.md` |
| `scripts/placebo.py` | Random-seed placebo → `tabs/placebo.md` |
| `scripts/figure.py` | `figs/figure1.png` |
| `data/derived/` | Village-level series the scripts produce |
| `notes/note.md` | The comment-length note |
| `notes/audits/` | Independent audits and their disposition |

## Running it

```
uv sync
make data       # ~16 MB download
make analysis   # ~9 minutes, almost all in communication.py
make lint
```

## Data

The replication package (datav4.0) is CC0. Harvard Dataverse
(doi:10.7910/DVN/U3BIHX) serves it only after a guestbook form, so
`download.py` fetches the copy on Jackson's website, which matches the
Dataverse file's listed size (16,037,457 bytes). The raw files are not
committed (the full archive unpacks to 1.9 GB). Stanford's server refuses
GitHub's runners, so CI downloads an unmodified copy attached to this
repository's `data-v4.0` release; the checksum is the same.

## Sources for the literature section

Checked against the text: Omodei and Arenas (horizon and controls, their
Table I) and the 2019 *REStud* seeding experiment (8.1, 6.9 and 11.7 calls).
Checked against an abstract or slides only: Bramoullé and Genicot (RePEc
abstract) and Akbarpour, Malladi and Saberi (seminar slides; the AER text was
not accessible).
