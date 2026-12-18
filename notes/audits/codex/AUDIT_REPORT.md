**Verdict — Table 3 and all 13 rows of the note’s table reproduce, but the evidence cannot establish that exposure alone explains the advantage or that eigenvector centrality wins.**

## Major findings

No critical data or implementation failure found. Line references R below point to [audit_work/results.txt](audit_work/results.txt), produced by the commands below. C, D and E denote communication, diffusion and eigenvector centrality. T is the village’s model period count. All comparisons use the five controls unless specified.

1. **The diffusion estimate survives almost intact. Its precision changes.**  
   **Ran** (notes/note.md:75–83, audit_work/check.py:137–176, R12,17,42,49,56,182–183,227–232). Adding T moves D from 0.02221 (0.00690) to 0.02337 (0.01595). T itself becomes −0.00118 (0.01507). With months, log months and log T respectively, D is 0.02164 (0.01565), 0.02862 (0.01068) and 0.02938 (0.01327). HC1 two-sided t-test p-values are .175, .011 and .033. Dropping village 9 pushes the two log results to .058 and .085. Comparing only villages at identical T with a separate intercept per horizon gives 0.02530 (0.01884), N=41. C does fall from .766 to .393 with linear T.  
   **Inference.** With D and T correlated .915, the sample poorly separates their contributions. The 82% and 85% describe variation in log scores, not shares of the association with take-up. Entry timing may also track village characteristics. Neither variable’s coefficient identifies a causal effect.

2. **A common horizon changes the question, and normalization changes the answer.**  
   **Ran** (note:81–93,111–122, R9,19,39,118,168–181,193,208–210). At T=6, D alone gives .01662 (.01949). Divide each leader average by the mean over its connected network and the coefficient is .14015 (.06723), HC1 t p=.044, even without exposure. Adding own T gives .12777 (.05323), p=.022. Subtracting the network mean instead gives .03379 (.01614) with T. Relative D at six and at own T correlate .9967.  
   **Inference.** Fixing the predictor while retaining different outcome dates tests a common-duration score against variable-duration outcomes. The paper explicitly targets adoption over the available time (Eq. 5). Longer exposure can amplify differences in network position. The exercise usefully tests what a time-blind score can predict, but “network content ... predicts nothing” is too broad. The denominator also removes differences in network scale. “Neighbors” here means the entire connected component, including leaders.  
   **Cross-check.** In panel.dta only 18 villages report empirical participation at t=6. Against that outcome D6 gives .05344 (.02076), p=.026 or .171 with leverage-adjusted HC3 errors, and C6 gives .368 (1.751). At t=4, N=39, D4 gives .02718 (.03054). These are exploratory. The last observed panel rate differs from Table 3’s nonleader rate by up to 4.04 percentage points.

3. **The asserted winner depends on the comparison.**  
   **Ran** (note:95–99,114–122, check.py:94–118, R11–24,86–87,119–121). E+T fits better in sample than D alone (.458 vs .442), using one more slope. Predict each village from the other 42 and root mean squared error in percentage points is **7.73 D, 7.82 E+T, 7.94 T, 8.12 C**. With T in each model the errors are 8.05 D, 8.41 C, 7.70 relative D and 7.75 relative E. Relative D and E correlate .978. With all six standard scores plus T, adding C raises R² from .506 to .531 and adding D to .522. Their slopes are .827 (1.159) and .051 (.046).  
   **Inference.** The differences do not establish superiority or equivalence. These are leave-one-out checks of the regressions with scores held fixed. C uses parameters estimated on these villages. The standardized associations of 2.175 and 2.027 points versus 3.470 and 3.876 are correct, but “60 percent” compares different predictors, scales and controls. It cannot measure how much of an effect survives.

4. **“Every conclusion unchanged” fails a direct check.**  
   **Ran** (note:129–131, scripts/regressions.py:175–184, R18–21,68–74,188–189,226). Omit the two-month village 9 and E+T’s E slope falls to 1.403 (.753), normal p=.062 versus .030. Relative E falls to .09089 (.04694), p=.053 versus .014. Omitting 20 or 29 separately also moves both relative scores above .05. C6 stays near −.334. With all villages, HC3, which gives more weight to errors at influential observations, and a t reference give p=.053 and .057 for relative D and E.  
   **Inference.** Signs are more stable than claims of significance. There are 35 residual degrees of freedom with two scores or a score and time, and 30 in Table 3 columns 3–4. The many related checks are sensitivities, not independent confirmations.

5. **The placebo retains the shared exposure and omits the paper’s controls.**  
   **Ran** (note:101–107, scripts/placebo.py:39–50, R88–90). Of 2,000 draws, 43.55% exceed +1.96, median 1.8600. Actual t=3.0221 ranks at 93.75%, so **125/2,000 = 6.25%** match or exceed it. Using both tails of t with 41 degrees of freedom gives 39.70% significant. With five controls the leader t is 3.2204 at the 97.30th percentile. Adding T gives 1.4651 at the 96.55th.  
   **Inference.** Random sets inherit each village’s network and calendar. Their rejection rate cannot apportion the two. Leaders were deliberately selected, so the ranks describe a benchmark, not random-assignment probabilities or the consequences of replacing leaders.

## Minor findings and numerical exceptions

- **Timing and denominator** (note:32–40,84–91). The port matches the supplied MATLAB loop. Only T−1 transmissions can affect participation by decision T. The final transmission has no subsequent decision. Eq. 5 counts T walk lengths, including returns to the source. Calling both T effective transmission rounds obscures the distinction. Reading decision 7 for six effective rounds gives −.280 (.594), R98.
- **High correlation hides a small systematic discrepancy.** In village 9 the port gives .002923 against .001879, about 56% high. It overshoots in 30/43 villages. Excluding the seed from numerator and denominator reduces root mean squared error from .001320 to .001015 and from .001298 to .001107 on the second run (R211–225). C6 then gives −.343 (.833) on run one. This is a plausible convention difference, not proof of a bug. The archive lacks the single-seed production routine.
- **Unspecified rerun** (note:92,150–154). The only seed in scripts/communication.py:37–38 is 20130726. I chose 20130727 for an independent repeat and got −.30777, rounding to **−.31**, not the reported −.30 (R109,201). The two six-period series correlate .999599. The reported second draw is unverifiable, not demonstrably wrong. Makefile:8–13 does not run it.
- **Reference values drifted.** scripts/regressions.py:117–140 still prints .35–.43, ≤.005 and .99 as comparison values. scripts/placebo.py:59 says 43%. The note’s .39–.47, .007, .9997 and 44% agree with the recomputation. The .39–.47 range uses normal tails. Using Stata-style t tails gives .40–.47 (R25–33). At note:72 the matching rows are 2–3, after controls only.
- **Size and labels** (note:124–129, R3–7,125,184). The .7585 correlation uses connected-component size. Using numHH gives .7358. Unit length fixes the root mean square at 1/√N, not the leader mean. The Stata label for degree says “corrected.” Village 1 has 21.111 versus 15.286 raw ties. Raw degree gives −.00415 (.00305). The “Fraction GM caste” variable ranges from 1.068 to 3.030. It matches the do-file but cannot literally be a fraction. The archive does not establish its coding.

## Reproduction evidence

Run from the repository root. No existing script is imported. The two simulation files store villages in MATLAB order and decisions 1–10 by column.

```sh
uv sync
uv run python audit_work/sim.py 20130726
uv run python audit_work/sim.py 20130727
uv run python audit_work/check.py > audit_work/results.txt
```

**Alignment and outcome** (GMMDiffusion/Main_models_1_3.m:29,48–57,90–130, scripts/common.py:20–26, audit_work/raw.py:27–66, R1–2,198–199,211–213). Both vectors agree element for element. All 43 IDs are unique. Every panel maximum t equals ceil(months/4)+1. This independently checks the period bin, not the exact month within it. Months span 2–35, T spans 2–10, mean 6.558. Full-village nonleader take-up reconstructed from MF and HHhasALeader differs from mf by at most .00000468, mean mf .184857.

| Village | Months | T | Raw nonleader share | D archived | D rebuilt | C archived | C rebuilt |
|---|---:|---:|---:|---:|---:|---:|---:|
|1|31|9|.214286|7.9435|7.94347|.150740|.152798|
|9|2|2|.168539|2.0635|2.06350|.001879|.002923|
|75|17|6|.237179|5.5935|5.59346|.062266|.062989|

**Table 3** (makeScienceTable3.do:22–47, check.py:30–45,94–157, R3,11–12,22–23). Unique expansions in order are numHH, savings, shgparticipate, fracGM_survey and fractionLeaders. I computed OLS and the robust covariance directly, multiplying squared-residual contributions by n/(n−k), including the intercept in k, as in [Stata’s manual](https://www.stata.com/manuals/p_robust.pdf#page=4). All published cells match at three decimals. Columns 3–4 give t-reference p=.106 and .063 for C and D, already weak evidence in the paper’s joint comparisons.

| Measure | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|
|C|.766 (.335)||.713 (.428)||
|D||.022 (.007)||.018 (.009)|
|Degree|||−.005 (.006)|−.003 (.006)|
|Eigenvector|||3.572 (2.330)|3.692 (2.265)|
|Betweenness|||1.709 (1.776)|1.710 (1.687)|
|Katz-Bonacich|||−.072 (.070)|−.106 (.063)|
|Decay|||.032 (.047)|.034 (.045)|
|Closeness|||−1.077 (1.551)|−.891 (1.496)|
|R²|.406|.442|.530|.515|

**Diffusion** (Eq. 5, check.py:48–71, R6–9). All supplied matrices are symmetric, binary, connected and match inGiant counts. Starting with ones, multiply by adjacency and divide by the largest eigenvalue each step, sum through T and average over flagged leaders. Maximum absolute errors are .0004603 for D and .00000392 for unit-length E, consistent with archive rounding.

**Communication code review** (paper Table 1 and text below Table 3, audit_work/sim.py:13–36). I solved the logistic score equations independently for 1,140 leaders and simulated 1,000 paths per leader with the same random draw order for the first run.

| MATLAB lines | scripts/communication.py | Result |
|---|---|---|
|Main_models_1_3.m:117–142|41–45,76|Intercept and first six covariates, pooled connected leaders. Coefficients −1.210, .007, −.283, .156, .179, −1.023, 1.147.|
|diffusion_model.m:7–16|51–56,79–84|Replace simultaneous leaders with one informed seed per simulation, as required by the paper’s node score.|
|20–26|57–59|Newly informed decide once before transmitting. Adoption persists.|
|29–34|60–63|All previously informed keep sending. Executable line 30 assigns .35 to adopters and .05 to others despite its reversed inline comment. Independent attempts give 1 minus the product of failure probabilities, exactly the log implementation on binary edges.|
|36|64,79–86|Count all adopters including the seed over connected households, average paths then leaders equally. Read decision T at index T−1.|

**Remaining number checks** (note:7–20,45–92,111–128,158–162). R7–21,25–33,91–102,190 reproduce all table coefficients, SEs and R² at printed precision, log R² .81723/.85294, correlations .82807/.91534, exposure 1.869 (.710) points, C own-T r=.999721 and maximum gap .002551. C at 4/6/8 gives −.277/−.336/−.243 with maximum R² gain .00687. Figure correlations are .83 and −.08. No other numerical mismatch found in the local analysis.

**Source checks, not recomputations** (note:124–154). [NBER footnote 14](https://www.nber.org/system/files/working_papers/w17743/w17743.pdf#page=11) uses sum one. [Omodei and Arenas](https://arxiv.org/pdf/1609.01455) use village exposure. The [Akbarpour et al. manuscript](https://www.scribd.com/document/969116873/Akbarpour-2023) reports 11 versus 10 and the [2019 experiment](https://academic.oup.com/restud/article/86/6/2453/5345571) reports 6.9 versus 8.1 calls. Neither tests this regression. I could not establish priority, the supplementary wording, the Bramoullé–Genicot attribution or current Dataverse access terms. The local ZIP SHA-256 matches scripts/download.py:15. I did not run Stata, MATLAB or the repository’s regenerating targets.
