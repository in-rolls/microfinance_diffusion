**Verdict:** The note's core finding—that Banerjee et al.'s (2013) communication and diffusion centralities owe most of their cross-village predictive edge over standard measures to embedding village-specific exposure time—holds up (and is confirmed cleanly by `panel.dta`), **but** the repository contains one confirmed implementation bug in the communication-centrality port (including the seed node), multiple inferential/reporting defects (`z` vs. `t`, one-sided placebo cutoff, stale check strings), and major overclaims in `notes/note.md` regarding single-village robustness, the unadjusted-$R^2$ horse race with $N=43$, and small-sample significance.

---

## Ranked Findings

### Critical

None. No bug or error overturns the central diagnosis that village-specific exposure $T_v$ accounts for the bulk of `communication_centrality_leader` and `diffusion_centrality_leader`'s variance and Table 3 advantage over time-invariant centralities.

---

### Major

#### M1. Communication-centrality port includes the seed household's own take-up (`scripts/communication.py:64`)
- **What is wrong:** `participation_path()` records `path[t] = participant.mean()`, which includes the seed node's own participation in the numerator and divides by $N$ (all giant-component households). The authors' `communication_centrality_leader` excludes the seed household.
- **Evidence (verified by code and exact analytical derivation):**
  - Command: `uv run python audit_work/check_4_communication.py` and `uv run python audit_work/check_8_panel_selection_and_fig1.py`
  - Exact analytical value for village 9 ($T=2$, $N=201$, zero Monte Carlo error):
    - Authors' `cross_sectional.dta`: `0.001879`
    - Port formula (incl. seed, $/N$): `0.002940` (**+56.5% error**, gap `+0.001061`, matching $\bar{p}_{\text{seed}}/N = 0.001009$)
    - Excluding seed (`/(N-1)`): `0.001941` (gap `+0.000062`); excluding seed (`/N`): `0.001931` (gap `+0.000052`)
  - Across all 43 villages (`data/derived/communication.csv` vs. `cross_sectional.dta`), `scripts/communication.py` is systematically biased upward: mean gap $= +0.000768$ ($t = 4.63$, $p = 3.5 \times 10^{-5}$, positive in 30/43 villages; fresh seed: $+0.000638$, $t = 3.65$, $p = 7.3 \times 10^{-4}$, 33/43 positive). Excluding the seed removes the bias (mean gap $= -0.000212$, $t = -1.27$, $p = 0.21$) and cuts RMSE on $T \le 5$ villages from `0.001279` to `0.000494`.
  - **Why the repo's check missed it:** Because $\bar{p}_{\text{seed}}/N \approx 0.001$ is tiny relative to the own-$T$ cross-village range (`0.002` to `0.185`, SD `0.045`), `cc_own_t` still correlates `0.9997` with the authors' series. `tabs/communication_check.md:6` printed `Mean, ours: 0.0661; authors': 0.0653` without investigating the `+0.0008` shift.
- **Impact on headline:** Fixing the bug leaves the common-horizon $T=6$ regression virtually unchanged (`b = -0.315`, SE `0.822`, $R^2 = 0.271$, $p_t = 0.704$ vs. repo `-0.336`, SE `0.839`, $R^2 = 0.271$), though at short horizons ($T=2$) the bug contributes over a third of the simulated value and injects $p_{\text{seed}}/N$ directly into the measure.

#### M2. Overclaim on single-village robustness (`notes/note.md:129-131`, `scripts/regressions.py:175-206`)
- **What is wrong:** `notes/note.md:129-131` claims *"the result does not depend on any single village: dropping the village exposed for only 2 months leaves every conclusion unchanged."* In fact, `scripts/regressions.py:175-206` only checked three numbers when dropping village 9 (`months == 2`)—`comm`, `comm6`, and `eig+T` $R^2$—and never checked p-values for `Eigenvector + exposure`, the relative-centrality specs, or any other village.
- **Evidence (verified by code):**
  - Command: `uv run python audit_work/check_5_6_numbers_and_reasoning.py` (Sections 6G–6H) and `uv run python audit_work/check_7_deep_dive.py` (Section 5)
  - Dropping village 9 (`months == 2`, $N=42$):
    - `Eigenvector + exposure`: `b` drops from `1.583 (SE 0.730, p_t = 0.037)` to `1.403 (SE 0.753, p_t = 0.071)` (loses 5% significance).
    - `Eigenvector relative + exposure`: `0.101 (0.041, p_t = 0.019)` $\to$ `0.091 (0.047, p_t = 0.061)` (loses 5% significance).
    - `DC relative + exposure`: `0.132 (0.052, p_t = 0.016)` $\to$ `0.120 (0.059, p_t = 0.049)` (and dropping both $\le 5$-month villages $v=9,15$ gives `p_t = 0.053`).
  - Leave-one-out across all 43 villages: dropping **village 20** (35 months, $N=156$, `mf = 0.397`, highest `ev_rel = 1.87`, leverage $h = 0.37$) collapses `Eigenvector + exposure` to `1.030 (p_t = 0.180)` and pushes `DC_own_rel + exposure` to `0.097 (p_t = 0.073)`; dropping village 29 pushes `EV_rel + exposure` to `p_t = 0.098`. Only `Exposure only` survives every leave-one-out (`max p_t = 0.029`).

#### M3. Unadjusted-$R^2$ horse race and small-sample `HC1` fragility with $N = 43$ (`notes/note.md:16-17, 56-70, 95-99`)
- **What is wrong:** Comparing `Eigenvector + exposure` ($R^2 = 0.458$, $k = 8$ parameters, $\text{df} = 35$) against `Diffusion centrality` ($R^2 = 0.442$, $k = 7$, $\text{df} = 36$) uses **unadjusted $R^2$**, giving `Eigenvector + exposure` a free parameter. With $N=43$ and high-leverage observations ($h_{\max} = 0.40$), `HC1` also understates small-sample uncertainty relative to `HC2`/`HC3`.
- **Evidence (verified by code):**
  - Command: `uv run python audit_work/check_7_deep_dive.py` (Sections 5, 8)
  - Parameter-penalized fit:
    - `Diffusion centrality` ($k=7$): $R^2 = 0.442$, **Adj $R^2 = 0.349$**, **LOO-CV $R^2 = +0.134$**
    - `Eigenvector + exposure` ($k=8$): $R^2 = 0.458$, **Adj $R^2 = 0.350$**, **LOO-CV $R^2 = +0.113$**
    - Thus `Eigenvector + exposure` essentially ties `Diffusion centrality` on Adjusted $R^2$ (`+0.001`) and **loses** on out-of-sample LOO-CV $R^2$ (`0.113` vs. `0.134`).
  - Small-sample `HC2`/`HC3` SEs (Student-$t$):
    - `Eigenvector + exposure`: `b = 1.583`, `HC1 = 0.730 (p_t = 0.037)`, **`HC2 = 0.791 (p_t = 0.053)`**, **`HC3 = 0.959 (p_t = 0.108)`**.
    - `DC_own_rel + exposure`: `HC3 p_t = 0.053`; `DC_common_rel + exposure`: `HC3 p_t = 0.063`; `EV_rel + exposure`: `HC3 p_t = 0.057`.
    - `Exposure only` (`HC3 p_t = 0.025`) and paper `Diffusion centrality` (`HC3 p_t = 0.007`) remain significant under `HC3`.

#### M4. Asymmetric / incomplete specification comparisons and undisclosed choices in the main table (`notes/note.md:56-99, 111-129`)
- **What is wrong:** Five specification choices tilt the presentation in `notes/note.md`:
  1. **Row 12 uses own-$T$ diffusion centrality, not common-$T$:** `scripts/regressions.py:48` puts `dc_own_relative` (still computed at each village's own $T$, $\text{corr}(T) = 0.19$) into the table labeled *"Diffusion relative to village mean + exposure"* (`0.132 (0.052)`, $R^2 = 0.471$). Using common-horizon $T=6$ (`dc_common_relative`) gives `0.128 (0.053)`, $p_t = 0.022$, $R^2 = 0.466$ (similar, but not disclosed).
  2. **Apples-to-oranges common-horizon comparison:** The table shows `Eigenvector + exposure` ($R^2 = 0.458$) alongside `Comm (T=6)` ($R^2 = 0.271$) and `Diff (T=6)` ($R^2 = 0.279$) **without** exposure. Adding exposure to common-horizon diffusion (`DC_t6 + T`) gives `b = +0.021 (SE 0.017, p_t = 0.220)`, $R^2 = 0.429$ (Adj $R^2 = 0.315$); `CC_t6 + T` gives `b = -0.329 (0.715, p_t = 0.649)`, $R^2 = 0.414$.
  3. **Symmetric prose for asymmetric `DC + T` vs. `CC + T` collinearity (`notes/note.md:77-79`):** Putting `DC` beside `T` (`corr = 0.915`, $\text{VIF} = 7.31$) leaves `DC`'s coefficient completely unchanged (`0.022 -> 0.023`, SE `0.016`) while driving `T` to `-0.001 (SE 0.015, p_t = 0.938)`. That is a collinearity impasse, not `T` eliminating `DC`. Exposure functional form also matters: linear `months` ($R^2 = 0.415, p_t = 0.011$) matches `trimesters` ($R^2 = 0.410$), whereas `log(months)` alone achieves only $R^2 = 0.350$ ($p_t = 0.079$) and leaves `DC` significant in `DC + log(months)` ($p_t = 0.011$). Conversely, nonparametric $T$ fixed effects (8 dummies, $R^2 = 0.543$, $\text{df} = 29$) render **every** centrality measure insignificant except betweenness (`Comm p = 0.53`, `DC p = 0.20`, `EV p = 0.13`, `DC_rel p = 0.16`, `EV_rel p = 0.21`).
  4. **Nonlinear $1/\sqrt{N}$ size control weakens `Eigenvector + exposure`:** `notes/note.md:126-129` notes that unit-length eigenvector centrality correlates `0.76` with $1/\sqrt{N}$ and linear `numHH` *"absorbs much but not all of this,"* yet never checks `Eigenvector + exposure` with $1/\sqrt{\text{numHH}}$ controlled. Replacing linear `numHH` with $1/\sqrt{\text{numHH}}$ drops `Eigenvector + exposure` to `1.428 (SE 0.816, p_t = 0.089)` (both size terms: `1.399, p_t = 0.125`).
  5. **Omitted standard centralities & Table 3 Cols 3–4:** Out of the paper's 6 standard centralities, the note only shows Eigenvector and Degree. **Betweenness centrality** actually outperforms Eigenvector alone (`b = 3.824, p_t = 0.001, R^2 = 0.382`) and plus exposure (`b = 2.906, p_t = 0.016, R^2 = 0.472`, Adj $R^2 = 0.366$, LOO $R^2 = +0.179$; though also fragile to dropping village 20, $p_t = 0.172$). The note also omits Table 3 Cols 3–4 with exposure; adding `trimesters` or `months` to Cols 3–4 makes all centrality and exposure terms insignificant (`p_t >= 0.11`, LOO $R^2 < 0$).
- **Evidence (verified by code):** `uv run python audit_work/check_5_6_numbers_and_reasoning.py` (Sections 6A–6E, 6J) and `uv run python audit_work/check_7_deep_dive.py` (Sections 3–4).

#### M5. Placebo test uses no controls and a one-sided normal cutoff (`scripts/placebo.py:49`, `notes/note.md:101-107`)
- **What is wrong:** `scripts/placebo.py:49` defines "significant at the 5 percent level" as `placebo_t > 1.96` (one-sided normal $z$ cutoff) instead of Stata's two-sided Student-$t(41)$ cutoff (`|t| > 2.0195`), and runs regressions **without** the paper's 5 controls.
- **Evidence (verified by code):**
  - Command: `uv run python audit_work/check_5_6_numbers_and_reasoning.py` (Check 5, Placebo) and `uv run python audit_work/check_7_deep_dive.py` (Section 7)
  - On the repo's exact `data/derived/placebo_t.csv` (2,000 draws, no controls): `t > 1.96` gives `43.55%` (printed `44%`), whereas proper two-sided `|t| > 2.0195` gives **`39.7%`** (`40%`; fresh seed: `38.4%`).
  - Running the placebo **with the paper's 5 controls** (matching Table 3 Col 2, $\text{df} = 36$, $t_{\text{crit}} = 2.0281$): `42.2%` of random draws are significant (confirming the calendar-driven false-positive rate), **but** the actual leaders' $t$ rises from `3.02` (`94th` percentile, ~1-in-16) to **`3.22` (`98.2nd` percentile, $p = 0.018$)**—contradicting the note's *"about a twentieth of the random draws match the leaders."*

#### M6. Counterfactual critique: common horizon is mismatched to the cross-sectional outcome—and `panel.dta` supplies the clean test the note missed
- **Conceptual issue (inferred from model structure, then verified on `panel.dta`):**
  - In `cross_sectional.dta`, `mf` is cumulative take-up at December 2010, after each village's own exposure $T_v \in [2,10]$. Evaluating `CC` or `DC` at a fixed $T=6$ to predict take-up observed at $T_v$ mismatches the predictor's horizon to the outcome's horizon. Under the paper's structural model, predicting December 2010 take-up requires $T_v$. Where the paper's Table 3 is genuinely unfair is pitting own-$T_v$ measures against time-invariant centralities *without* controlling for $T_v$, and interpreting the result as showing that model-based centralities better identify *whom to seed*.
  - **What `panel.dta` proves (verified by code):** `uv run python audit_work/check_5_6_numbers_and_reasoning.py` (Section 6I) and `uv run python audit_work/check_8_panel_selection_and_fig1.py` (Section 1):
    1. **Exposure effect is genuine post-entry accumulation, not pure early-entry selection:** First-trimester take-up (`mf_t1`, mean `15.1%`, already `81.9%` of eventual `18.5%`) is uncorrelated with eventual exposure `T` (`r = +0.093, p = 0.554`; OLS with controls `b = +0.0052, p_t = 0.444`). Post-trimester-1 growth (`cs.mf - mf_t1`) drives the slope (`b = +0.0135, p_t = 0.036`; within-village FE slope on `t >= 1` is `+0.0092`/trimester, cluster SE `0.0022`, $p = 0.0002$).
    2. **Matched-horizon panel test confirms the note's core critique cleanly:** Regressing `dynamicMF_empirical` at a **fixed elapsed trimester** $t \in \{2,3,4,5\}$ ($N = 42, 41, 39, 33$) on centralities computed at that **exact same $t$** (plus the 5 controls), `CC_t` ($p_t = 0.67\text{–}0.99$) and raw `DC_t` ($p_t = 0.37\text{–}0.62$) still predict nothing, whereas relative eigenvector centrality (`ev_rel`) is significant at every horizon ($p_t = 0.018\text{–}0.032$) and relative diffusion centrality (`dc_t_rel`) is borderline positive ($p_t = 0.067\text{–}0.189$). (Note also why `CC_t6` is negative in levels: it is a village *fraction* scaling with $1/N$, though converting to expected headcount `cc_t6 * N_giant` still yields `b = -0.0021, p_t = 0.562`.)

---

### Minor

#### m1. `statsmodels` `HC1` uses asymptotic normal $z$-test (`use_t=False`) instead of Stata's Student-$t$ (`scripts/regressions.py:24`)
- `sm.OLS(...).fit(cov_type="HC1")` defaults to `use_t=False`. For common-horizon diffusion centrality ($T=2\dots 10$), `scripts/regressions.py:117` reports $p_z \in [0.3932, 0.4668]$ (`notes/note.md:84`: `"0.39 and 0.47"`), whereas Stata's $t(36)$ gives $p_t \in [0.3988, 0.4715]$ (`0.40 to 0.47`). In the paper's Table 3 Col 3, `communication_centrality_leader` has $p_z = 0.0959$ vs. Stata $p_t = 0.1063$.

#### m2. Ambiguous denominator in `corr(eigenvector, 1/sqrt(N)) = 0.76` (`notes/note.md:127-128`, `scripts/regressions.py:171`)
- `0.7585` (`0.76`) uses giant-component size (`n_giant`), not total village households (`numHH`), for which `corr(ev, 1/sqrt(numHH)) = 0.7358` (`0.74`).

#### m3. Stale check strings, incomplete logging, and unreproducible second seed
- `scripts/regressions.py:121, 132` and `scripts/placebo.py:59` still print outdated `"Note"` reference values (`0.35 to 0.43`, `≤ 0.005`, `43%`) in `tabs/regressions.md` and `tabs/placebo.md`, out of sync with `notes/note.md` (`0.39 to 0.47`, `0.007`, `44%`).
- `scripts/communication.py:101` prints `r` to only 3 decimal places (`1.000`) and never prints the max village gap (`0.002551`), even though `notes/note.md:89` cites `0.9997` and `0.003`.
- `notes/note.md:91-92` reports a second-seed run moving `cc_t6` from `-0.34` to `-0.30`, with no script or seed recorded in the repo. (Independent fresh seed `987654321` gives `-0.307`, SE `0.827`, $r = 0.9995$ with the repo's `cc_t6`.)
- `scripts/common.py:19` and `README.md:50` claim exposure appears nowhere in the Stata files; while `TMonths` does not, `T = ceil(TMonths/4) + 1` is present in `panel.dta` as `max(t)` per village (`0` mismatches across all 43 villages).

---

## Check-by-Check Summary (Items 1–7)

| Check | Status | Verified Result & Script |
|---|---|---|
| **1. Alignment** (`VILLAGES`, `MONTHS`, `T`, networks) | **Verified clean** (1 minor doc note: m3) | Exact match of `VILLAGES` and `MONTHS` to `Main_models_1_3.m` (and `Main_models_2_4.m`, `simulaton_model3.m`). `cross_sectional.dta` has identical village order. All 43 `adjacencymatrix.mat` matrices are binary, symmetric, zero-diagonal, match `inGiant{v}.csv`, and reproduce `eigenvector_centrality_leader` to `3.9e-6`. Independent check: `panel.dta` `max(t) == ceil(TMonths/4)+1` and last non-missing empirical trimester `== ceil(TMonths/4)` for all 43 villages. (`audit_work/check_1_2_alignment_table3.py`, `check_8_panel_selection_and_fig1.py`) |
| **2. Table 3 reproduction** (abbreviations, `HC1`, Cols 1–4) | **Verified clean** on point est./SE/$R^2$ (`use_t` note: m1) | Stata abbreviations `numHH sav shg fracGM fractionLeader` resolve uniquely to `numHH`, `savings`, `shgparticipate`, `fracGM_survey`, `fractionLeaders`. `HC1` matches Stata `robust` SEs exactly. All 16 coefs, 16 SEs, and 4 $R^2$ values in Table 3 Cols 1–4 reproduce to 3 decimal places. (`audit_work/check_1_2_alignment_table3.py`) |
| **3. Diffusion centrality** (Eq. 5, $q=1/\lambda_1$, own $T$) | **Verified clean** | Reproduces `diffusion_centrality_leader` to $r = 0.9999999993$, max gap `0.000460` (village 20: `10.502540` vs. `10.503`). Gap is 100% explained by Matlab `csvwrite` 5-significant-digit rounding (`%.5g`). `T = ceil(m/4)` without `+1` fails (`max gap = 1.06`). (`audit_work/check_3_diffusion.py`) |
| **4. Communication centrality port** (`communication.py` vs. `diffusion_model.m`) | **Major bug (M1)**; core dynamics clean | Logit on 1,140 giant-component leaders, take-up/transmission order, persistent transmission (`qN=0.05, qP=0.35`), and `-expm1(log1p(-q) @ A)` match `diffusion_model.m` exactly. **Bug:** `communication.py:64` includes the seed node (`+56.5%` error on village 9; mean bias `+0.000768`, $p = 3.5 \times 10^{-5}$), masked by own-$T$ variance ($r = 0.9997$). Fixing it leaves $T=6$ regression unchanged (`-0.315 (0.822)`). (`audit_work/check_4_communication.py`, `check_8_panel_selection_and_fig1.py`) |
| **5. Every number in `notes/note.md`** | **Mostly matches**; discrepancies in M5, m1–m3 | All 13 main-table rows, log-$R^2$ (`81.7% -> 82%`, `85.3% -> 85%`), correlations (`0.828 -> 0.83`, `0.915 -> 0.92`), mean take-up (`18.49% -> 18.5%`), per-SD effects (`3.5, 3.9, 2.2, 2.0`), Figure 1 correlations (`0.83`, `-0.08`), and exposure slope (`1.9 (0.7)`) match. Exceptions: common-$T$ DC p-values are `0.40–0.47` under $t(36)$ (not `0.39–0.47`); placebo 5% share is `40%` under two-sided $t(41)$ (not `44%`); `corr(ev, 1/sqrt(numHH)) = 0.74` (not `0.76`, which uses `n_giant`); second-seed `-0.30` is unscripted; single-village claim fails (M2). (`audit_work/check_5_6_numbers_and_reasoning.py`, `check_7_deep_dive.py`, `check_8_panel_selection_and_fig1.py`) |
| **6. Reasoning & counterfactuals** | **Major issues (M2–M6)** | Core exposure critique is sound and strengthened by `panel.dta` (M6), but unadjusted-$R^2$ horse race (M3), single-village robustness claim (M2), `HC3` fragility (M3), asymmetric/undisclosed specs (M4), and no-controls placebo (M5) overstate the precision and breadth of the secondary claims. |
| **7. Other / Untestable** | **Noted** | (a) Untestable locally (as `README.md:82-87` also flags): the `"Is this new?"` literature claims and the NBER working-paper eigenvector normalization claim (`notes/note.md:124-146`). (b) Incidental error in the original paper (`paper.pdf:7`): the paper reports the 10th percentile of leaders' communication centrality as `0.001`; in `cross_sectional.dta` the 10th percentile is `0.015` (the minimum is `0.0019`). |

---

## Verified vs. Inferred

- **Verified by running independent code (`audit_work/*.py`):** All alignment checks, Table 3 Cols 1–4 reproduction, diffusion/eigenvector recomputation and Matlab `%.5g` rounding match, logit coefficients and `diffusion_model.m` simulation variants, exact analytical $T=2$ proof of the seed-inclusion bug, every regression/correlation/placebo/panel/LOO/$HC2$/$HC3$ statistic reported above, and Figure 1 panel correlations.
- **Inferred / conceptual:** Interpretation of the common-horizon counterfactual relative to the paper's December 2010 cross-sectional estimand vs. its seed-selection policy claim (M6), and the identification-impasse interpretation of `DC + T` collinearity ($\text{VIF} = 7.31$).
- **Untestable from local inputs:** Literature novelty claims and NBER working paper normalization statement (`notes/note.md:124-146`).
