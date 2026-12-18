# Independent audits

On 2026-12-18 two coding agents, Codex CLI and agy (Antigravity CLI), audited
commit 9895f13 independently. Each worked in its own copy of the repository,
recomputed from the raw replication files with its own code, and was told not
to trust the README, the note or `tabs/`. Each folder holds the agent's report
and the scripts it wrote; paths and line numbers in the reports refer to
9895f13.

## What changed in response

| Finding | Raised by | Resolution |
|---|---|---|
| Simulated communication centrality counted the seed household's own take-up (upward bias of about p/N, 30 of 43 villages above the authors' series) | agy (major), Codex (minor) | Seed excluded; now 20/43 above, mean gap -0.0001 (`scripts/communication.py`) |
| "Eigenvector + exposure beats both new measures" rested on unadjusted R² with one extra regressor | both | Note now reports adjusted R² and leave-one-out error; claim softened to "about as well" |
| "Dropping the 2-month village leaves every conclusion unchanged" was false | both | Removed; `tabs/regressions.md` now has a leave-one-village-out table, and the note discusses village 20 |
| p-values used normal tails, not Stata's t tails | both | `use_t=True` throughout |
| Placebo used a one-sided cutoff and no controls | both | Two-sided t test, with and without controls (`scripts/placebo.py`) |
| "60 percent of reported size" compared different predictors | Codex | Removed |
| Cross-sectional common horizon mismatches the outcome's date; the panel allows a matched test | both; agy ran it | New `scripts/panel.py`; it is now the note's main evidence |
| Relative centrality is fragile under HC3 and single-village drops | both | Reported in the note and in `tabs/regressions.md` |
| Second-seed run not scripted | both | Two seeds now run in `scripts/communication.py` |
| Stale comparison values in `tabs/` | both | Comparison column removed |
| Eigenvector size correlation: giant-component size (0.76) vs numHH (0.74) | both | Both reported; note names the giant component |
| NBER working paper's eigenvector normalization | Codex cites footnote 14 | Claim dropped from the note; not verified here |

The audited code was the Python pipeline. On 2026-12-18 the repository was
ported to R (kableExtra tables, macros for every number in the text, the
`know_hidden` layout); the R port reproduces the same results, with the seed
fix and inference changes above carried over.
