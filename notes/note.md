# Months, not centrality: a note on "The Diffusion of Microfinance"

Banerjee, Chandrasekhar, Duflo and Jackson (*Science*, 2013) report that the
communication centrality of the households first told about a microfinance
program "substantially outperforms other standard network measures of
centrality in predicting microfinance participation," and that the simpler
diffusion centrality "inherits its predictive properties." That advantage comes
from the calendar. Both measures are computed over a village-specific horizon,
the number of four-month periods the lender had operated in the village, and
that horizon accounts for 82 percent of the variance in leaders' communication
centrality and 85 percent in their diffusion centrality (both in logs). The
standard measures they are compared with contain no time. The authors' own
panel lets the comparison be made at equal elapsed time: take-up in every
village after the same number of trimesters, against centrality over the same
horizon. There, neither communication nor diffusion centrality predicts take-up
at any horizon (p between 0.31 and 0.80). In the cross-section, a standard
measure plus exposure predicts about as well as the new measures, not better.
What remains is a modest and fragile association between take-up and how
central the leaders are relative to the rest of their own village, about 2
points of take-up per standard deviation on a base of 18.5 percent.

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
centrality is the share of the other households that would end up
participating if a given household were the only one informed, simulated from
the paper's estimated diffusion model over the same T rounds. The paper sets T
as follows: "For each village, we set T to the number of trimesters during
which the village was exposed to BSS (6.6 on average)." Exposure ran from 2 to
35 months, so T, which the authors' code computes as ceil(months/4) + 1, runs
from 2 to 10. Degree, eigenvector, betweenness, closeness, decay and
Katz-Bonacich centrality contain no time at all. The horse race therefore pits
two measures that know how long each village has had the lender against six
that do not.

Time matters for take-up because a village that has had the lender for three
years has had more chances to join than one that has had it for three months.
Take-up rises 1.9 points per trimester of exposure (SE 0.7), conditional on the
paper's controls. This is accumulation after entry, not early selection: take-up
after the first trimester is unrelated to how long a village was eventually
observed (correlation 0.09).

## Evidence

All regressions use the authors' replication files, the paper's five controls,
and heteroskedasticity-robust (HC1) standard errors with t-distribution
p-values, as Stata reports them. Leaders' communication centrality correlates
0.83 with months since entry; diffusion centrality correlates 0.92 with T.

### Take-up and centrality at the same elapsed time

The cross-sectional outcome is take-up at each village's last observation, so
villages differ in how long the lender had been there. The authors' panel file
records take-up after each trimester. Taking every village observed at
trimester t, and computing centrality over the matching horizon (T = t + 1, the
authors' own alignment), compares like with like and leaves no exposure
difference for the measure to absorb.

| Trimester (villages) | 1 (43) | 2 (42) | 3 (41) | 4 (39) | 5 (33) |
|---|---|---|---|---|---|
| Communication | -34.0 (32.7) | -2.00 (7.84) | -0.79 (3.18) | -0.79 (1.59) | -0.56 (1.04) |
| p | 0.31 | 0.80 | 0.80 | 0.62 | 0.60 |
| Diffusion | -0.024 (0.049) | 0.027 (0.037) | 0.025 (0.027) | 0.021 (0.024) | 0.010 (0.021) |
| p | 0.63 | 0.47 | 0.36 | 0.39 | 0.62 |
| Eigenvector, relative to village mean | 0.020 (0.058) | 0.091 (0.041) | 0.100 (0.041) | 0.121 (0.049) | 0.131 (0.057) |
| p (HC1 / HC3) | 0.74 / 0.80 | 0.03 / 0.07 | 0.02 / 0.05 | 0.02 / 0.05 | 0.03 / 0.08 |

At equal elapsed time, neither model-based measure predicts take-up at any
horizon, and their point estimates are small or negative. Matching take-up at
trimester t to centrality at T = t instead gives the same picture. Figure 1(B)
shows these estimates in take-up points per standard deviation.

### The cross-section

| Specification | Centrality coef. (SE) | p | Exposure (SE) | R² | Adj. R² | LOO RMSE |
|---|---|---|---|---|---|---|
| Controls only | | | | 0.267 | 0.168 | 8.42 |
| Communication centrality | 0.766 (0.335) | 0.028 | | 0.406 | 0.307 | 8.12 |
| Diffusion centrality | 0.022 (0.007) | 0.003 | | 0.442 | 0.349 | 7.73 |
| Eigenvector centrality | 1.721 (0.954) | 0.080 | | 0.324 | 0.212 | 8.46 |
| Betweenness centrality | 3.824 (1.086) | 0.001 | | 0.382 | 0.279 | 7.73 |
| Exposure only | | | 0.019 (0.007) | 0.410 | 0.311 | 7.94 |
| Communication + exposure | 0.393 (0.674) | 0.563 | 0.011 (0.013) | 0.421 | 0.306 | 8.41 |
| Diffusion + exposure | 0.023 (0.016) | 0.152 | -0.001 (0.015) | 0.442 | 0.330 | 8.05 |
| Eigenvector + exposure | 1.583 (0.730) | 0.037 | 0.018 (0.006) | 0.458 | 0.350 | 7.82 |
| Betweenness + exposure | 2.906 (1.150) | 0.016 | 0.015 (0.007) | 0.472 | 0.366 | 7.53 |
| Communication, common T = 6 | -0.343 (0.833) | 0.683 | | 0.272 | 0.150 | 8.66 |
| Diffusion, common T = 6 | 0.017 (0.019) | 0.399 | | 0.279 | 0.159 | 8.64 |

LOO RMSE is the root mean squared error, in points of take-up, from predicting
each village with a regression fitted to the other 42. The first rows
reproduce the paper's Table 3 to the third decimal.

Three things follow. First, the cross-section cannot separate the new measures
from exposure. Put diffusion centrality beside T and its coefficient is
unchanged (0.023) but its standard error more than doubles, while T's
coefficient goes to zero: with a correlation of 0.92, 43 villages cannot say
which of the two carries the association. That is why the panel comparison
above is the cleaner test.

Second, the model-based measures are not better predictors than standard ones.
Out of sample, communication centrality (8.12) predicts worse than exposure
alone (7.94). Diffusion centrality and betweenness centrality, which contains no
time, predict equally well (7.73 each). A standard measure plus exposure does
about as well as diffusion centrality: eigenvector plus exposure has adjusted
R² 0.350 against 0.349 and out-of-sample error 7.82 against 7.73; betweenness
plus exposure does slightly better on both. None of these differences is large
enough to rank the measures.

Third, recomputing the new measures over one common horizon removes their
association with take-up. Diffusion centrality at any common T from 2 to 10
gives p-values between 0.40 and 0.47. Communication centrality at a common
horizon of 4, 6 or 8 trimesters has a negative, insignificant coefficient and
adds at most 0.007 to R-squared. (This comparison holds the predictor's horizon
fixed while the outcome is still measured at different dates; the panel test
above removes that mismatch and agrees.)

Communication centrality at a common horizon has to be simulated, because the
archive contains the authors' series but not the code that produced it. I
ported their Matlab simulation (GMMDiffusion/diffusion_model.m) to a single
seed household, using the paper's estimates (qN = 0.05, qP = 0.35) and the
leader participation logit in the same code, and counted take-up among the
other households. At each village's own horizon the port correlates 0.9997 with
the authors' series, with no systematic gap (mean difference -0.0001, 20 of 43
villages above). Two runs with different random seeds give horizon-6
coefficients of -0.34 and -0.32.

### A placebo

Replace the leaders with randomly chosen households, the same number in each
village, and compute their diffusion centrality at the village's own T. Across
2,000 draws, 40 percent of random seed sets predict take-up at the 5 percent
level without controls, and 42 percent with the paper's controls. Random
households inherit each village's network and calendar, so most of the
headline significance is available without knowing who the leaders are. The
leaders still rank high: their t of 3.02 without controls is at the 94th
percentile, and 3.22 with controls is at the 97th. The placebo shows how
little the significance test alone says about the leaders; it cannot apportion
the rest between network and calendar.

## What survives

Leaders who are central relative to the rest of their own village are followed
by more take-up. In the cross-section with exposure, leaders' diffusion
centrality divided by the village mean has a coefficient of 0.132 (SE 0.052)
and relative eigenvector centrality 0.101 (SE 0.041), about 2 points of
take-up per standard deviation (2.2 and 2.0). In the panel, relative
eigenvector centrality is positive at every trimester from 2 to 5. This is the
one network result that survives holding time fixed.

It is fragile. With small-sample (HC3) standard errors the cross-sectional
p-values are 0.053 for relative diffusion and 0.057 for relative eigenvector
centrality, and 0.05 to 0.08 in the panel. Dropping single villages pushes them
to 0.07 to 0.10. One village, number 20 (35 months of exposure, 40 percent
take-up), moves almost every estimate here, including the paper's own: without
it, communication centrality has p = 0.089 and eigenvector plus exposure
p = 0.18. The safe reading is a positive association of modest size, not an
established effect.

So the first part of the paper's finding, that the position of the
first-informed matters, survives in a weaker form: what predicts take-up is
leaders' position relative to their village, not the model-based measures. The
second part, that model-based centrality predicts better than standard
measures, does not: among measures given the same information about time, the
standard ones do as well.

One smaller point. Eigenvector centrality in the replication data is scaled to
unit Euclidean length, so the average leader score shrinks with village size
(correlation 0.76 with one over the square root of the network's size). The
paper's linear control for the number of households absorbs much but not all
of this, which may put raw eigenvector centrality at a disadvantage in the
horse race; the relative version removes the scale.

## Is this new?

I found no published comment or replication that makes this point. Omodei and
Arenas (*Applied Network Science* 2016; arXiv 1609.01455) build a multilayer
"diffusion versatility" on the same 43 villages, set T to "the number of
trimesters during which the village was exposed to the microfinance
institution," and use the paper's five controls without an exposure control.
Akbarpour, Malladi and Saberi ("Just a Few Seeds More," *American Economic
Review* 2025) simulate the paper's diffusion model on its village networks and
find that seeding a few extra random households matches seeding by diffusion
centrality; they do not reanalyze the cross-village regressions. Bramoullé and
Genicot ("Diffusion Centrality: Foundations and Extensions," *Journal of
Economic Theory* 2024) give the measure theoretical foundations and correct a
minor inconsistency in the model's description. The authors' own later field
experiment in 213 other Karnataka villages (*Review of Economic Studies* 2019)
received 8.1 calls on average with random seeds, 6.9 with village elders and
11.7 with seeds nominated by villagers, which fits the result here that formal
position is not what matters. These searches covered the obvious venues and
terms but were not exhaustive.

## Reproducing this

The authors' replication package (datav4.0, CC0) is on Harvard Dataverse
(doi:10.7910/DVN/U3BIHX), behind a guestbook form, and on Matthew Jackson's
website without one. `make data` downloads the website copy and checks its
SHA-256; `make analysis` reproduces every number and the figure. Two
independent audits of the code and claims are in notes/audits/.

![Figure 1](../figs/figure1.png)

*Figure 1.* (A) Leaders' communication centrality from the authors' file
against months since BSS entered the village. (B) Take-up after the same
number of trimesters in every village observed that long, against leaders'
centrality over the matching horizon: take-up points per standard deviation,
with 95 percent confidence intervals, net of the paper's controls.
