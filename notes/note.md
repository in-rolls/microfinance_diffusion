# Months, not centrality: a note on "The Diffusion of Microfinance"

Banerjee, Chandrasekhar, Duflo and Jackson (*Science*, 2013) report that the
communication centrality of the households first told about a microfinance
program "substantially outperforms other standard network measures of
centrality in predicting microfinance participation," and that the simpler
diffusion centrality "inherits its predictive properties." The advantage comes
from the calendar. Both measures are computed over a village-specific horizon,
the number of four-month periods the lender had operated in the village, and
that horizon accounts for 82 percent of the variance in leaders' communication
centrality and 85 percent of the variance in their diffusion centrality (both
in logs). Hold the horizon fixed and communication centrality predicts nothing:
the coefficient is -0.34 (SE 0.84) and R-squared rises from 0.267 for the
paper's controls to 0.271. Trimesters of exposure, entered as a plain control,
predict take-up as well as communication centrality does (R-squared 0.410
against 0.406), and eigenvector centrality plus exposure beats both new
measures (0.458 against 0.406 and 0.442). A smaller claim survives: leaders who
are central relative to the rest of their own village are followed by more
take-up, about 2 points per standard deviation on a base of 18.5 percent,
against 3.5 to 3.9 points in the paper's specification.

## The construction

The outcome is the share of non-leader households in each of 43 Karnataka
villages that joined Bharatha Swamukti Samsthe (BSS), averaging 18.5 percent.
BSS began by informing village "leaders," households such as teachers,
shopkeepers and self-help group heads, so the leaders are the injection points.
The paper regresses take-up on the leaders' average centrality and five
controls: number of households, savings, self-help group participation, caste
composition and the fraction of households that are leaders.

Diffusion centrality sums the expected number of times each household's
message reaches others over T rounds of transmission, with passing probability
q equal to the inverse of the network's largest eigenvalue. Communication
centrality is the share of households that would end up participating if a
given household were the only one informed, simulated from the paper's
estimated diffusion model over the same T rounds. The paper sets T as follows:
"For each village, we set T to the number of trimesters during which the
village was exposed to BSS (6.6 on average)." Exposure ran from 2 to 35 months,
so T, which the authors' code computes as ceil(months/4) + 1, runs from 2 to
10. Degree, eigenvector, betweenness, closeness, decay and Katz-Bonacich
centrality contain no time at all. The horse race therefore pits two measures
that know how long each village has had the lender against six that do not.

Time matters for take-up for the obvious reason that a village that has had the
lender for three years has had more chances to join than one that has had it
for three months. Take-up rises 1.9 points per trimester of exposure (SE 0.7),
conditional on the paper's controls.

## Evidence

All regressions use the authors' cross-sectional file from their replication
archive, the paper's five controls, and heteroskedasticity-robust (HC1)
standard errors, as in their Table 3. N = 43.

| Specification | Centrality coefficient (SE) | Trimesters of exposure (SE) | R² |
|---|---|---|---|
| Controls only | | | 0.267 |
| Communication centrality | 0.766 (0.335) | | 0.406 |
| Diffusion centrality | 0.022 (0.007) | | 0.442 |
| Eigenvector centrality | 1.721 (0.954) | | 0.324 |
| Degree | -0.001 (0.002) | | 0.269 |
| Exposure only | | 0.019 (0.007) | 0.410 |
| Communication + exposure | 0.393 (0.674) | 0.011 (0.013) | 0.421 |
| Diffusion + exposure | 0.023 (0.016) | -0.001 (0.015) | 0.442 |
| Eigenvector + exposure | 1.583 (0.730) | 0.018 (0.006) | 0.458 |
| Communication at a common horizon of 6 (simulated) | -0.336 (0.839) | | 0.271 |
| Diffusion at a common horizon of 6 | 0.017 (0.019) | | 0.279 |
| Diffusion relative to village mean + exposure | 0.132 (0.052) | 0.017 (0.006) | 0.471 |
| Eigenvector relative to village mean + exposure | 0.101 (0.041) | 0.017 (0.006) | 0.464 |

The first two rows reproduce the paper's Table 3 to the third decimal. Three
results follow from the rest.

First, the new measures cannot be told apart from exposure. Leaders'
communication centrality correlates 0.83 with months since entry, and
diffusion centrality correlates 0.92 with T. Put either measure beside T and
both coefficients lose precision; neither survives on its own terms, and the
communication coefficient halves.

Second, the network content of the new measures predicts nothing once the
horizon is common. Recomputing diffusion centrality with the same T for every
village, at any value from 2 to 10, gives coefficients with p-values between
0.39 and 0.47. The archive contains the authors' communication centrality
series but not the code that produced it, so I ported their Matlab simulation
of the information model (GMMDiffusion/diffusion_model.m) to a single seed
household, using the paper's estimates (qN = 0.05, qP = 0.35) and the leader
participation logit in the same code. At each village's own horizon the port
correlates 0.9997 with the authors' series (largest village-level gap 0.003).
At a common horizon of 4, 6 or 8 trimesters its coefficient is negative and
insignificant, and it adds at most 0.007 to R-squared. A second run with a
different random seed moves the horizon-6 coefficient from -0.34 to -0.30.
Figure 1 shows both halves of the argument.

Third, a standard measure given the same information wins the horse race.
Eigenvector centrality plus trimesters of exposure explains more of the
variation in take-up than either communication or diffusion centrality. The
paper's claim that the model-based measures "substantially outperform"
standard ones compares measures that differ in whether they contain time.

A placebo makes the same point from the other direction. Replace the leaders
with randomly chosen households, the same number in each village, and compute
their diffusion centrality at the village's own T. Across 2,000 draws, 44
percent of random seed sets predict take-up at the 5 percent level without
controls (median t = 1.86). The actual leaders' t of 3.02 sits at the 94th
percentile. Most of the headline significance belongs to the village and its
calendar; about a twentieth of the random draws match the leaders.

## What survives

Leaders' position relative to their own neighbors still predicts take-up after
exposure is held fixed. Leaders' diffusion centrality divided by the village
mean has a coefficient of 0.132 (SE 0.052), and eigenvector centrality divided
by the village mean has 0.101 (SE 0.041). A standard deviation of either is
worth about 2 points of take-up (2.2 and 2.0), against 3.5 to 3.9 points for
one standard deviation of communication or diffusion centrality in the paper's
specification. So the first part of the paper's finding, that the centrality of
the first-informed predicts eventual adoption, holds at roughly 60 percent of
its reported size. The second, that model-based centrality is the better
predictor, does not hold. Among measures that share the same information about
time, eigenvector centrality does as well as or better than the measures the
paper introduces.

Two smaller points belong in a full comment. The NBER working paper describes
eigenvector centrality as normalized to sum to one; the replication data and
the supplementary material use unit Euclidean length, which makes the average
leader score shrink with the square root of village size (correlation with
1/sqrt(N) of 0.76). The paper controls for size linearly, which absorbs much
but not all of this. And the result does not depend on any single village:
dropping the village exposed for only 2 months leaves every conclusion
unchanged.

## Is this new?

I found no published comment or replication that makes this point. Omodei and
Arenas (arXiv 1609.01455) build a multilayer "diffusion versatility" on the
same 43 villages and inherit the same village-specific T without an exposure
control. Akbarpour, Malladi and Saberi ("Just a Few Seeds More") use the
paper's networks to show by simulation that 11 random seeds diffuse about as
well as 10 central ones; they do not reanalyze the cross-village regressions.
Bramoullé and Genicot (AMSE WP 2018-37) correct a minor inconsistency in the
model's description. The authors' own later field experiment (Banerjee,
Chandrasekhar, Duflo and Jackson, *Review of Economic Studies* 2019) found that
seeding village elders did no better than random seeding (6.9 calls against
8.1), which fits the result here. These searches covered the obvious venues and
terms but were not exhaustive.

## Reproducing this

The authors' replication package (datav4.0, CC0) is on Harvard Dataverse
(doi:10.7910/DVN/U3BIHX), behind a guestbook form, and on Matthew Jackson's
website without one. `make data` downloads the website copy and checks its
SHA-256; `make analysis` reproduces every number and the figure. The repository
README maps each number to the script that produces it.

![Figure 1](../figs/figure1.png)

*Figure 1.* (A) Leaders' communication centrality from the authors' file
against months since BSS entered the village. (B) Added-variable plot: take-up
against communication centrality simulated at one 6-trimester horizon for every
village, both net of the paper's five controls; the fitted slope is the
regression coefficient in the table.
