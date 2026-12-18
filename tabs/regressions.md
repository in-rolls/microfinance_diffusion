# Regressions in the note

OLS, HC1 standard errors, N = 43, the paper's five controls in every row.
Communication and diffusion centrality rows use the authors' series.

| Specification | Centrality coef. (SE) | Trimesters of exposure (SE) | R² |
|---|---|---|---|
| Controls only |  |  | 0.267 |
| Communication centrality | 0.766 (0.335) |  | 0.406 |
| Diffusion centrality | 0.022 (0.007) |  | 0.442 |
| Eigenvector centrality | 1.721 (0.954) |  | 0.324 |
| Degree | -0.001 (0.002) |  | 0.269 |
| Exposure only |  | 0.019 (0.007) | 0.410 |
| Communication + exposure | 0.393 (0.674) | 0.011 (0.013) | 0.421 |
| Diffusion + exposure | 0.023 (0.016) | -0.001 (0.015) | 0.442 |
| Eigenvector + exposure | 1.583 (0.730) | 0.018 (0.006) | 0.458 |
| Communication at a common horizon of 6 (simulated) | -0.336 (0.839) |  | 0.271 |
| Diffusion at a common horizon of 6 | 0.017 (0.019) |  | 0.279 |
| Diffusion relative to village mean + exposure | 0.132 (0.052) | 0.017 (0.006) | 0.471 |
| Eigenvector relative to village mean + exposure | 0.101 (0.041) | 0.017 (0.006) | 0.464 |

## Numbers quoted in the text

| Claim | Note | Recomputed |
|---|---|---|
| R² of log communication centrality on log T | 0.82 | 0.817 |
| R² of log diffusion centrality on log T | 0.85 | 0.853 |
| corr(communication centrality, months) | 0.83 | 0.828 |
| corr(diffusion centrality, T) | 0.92 | 0.915 |
| Mean take-up | 18.5% | 18.5% |
| Exposure in months instead of trimesters: coef, R² | n/a | 0.005 (0.002), R² 0.415 |
| p-values, diffusion centrality at common T = 2..10 | 0.35 to 0.43 | 0.39 to 0.47 |
| Simulated communication at common T = 4: coef (SE), ΔR² | negative, ≤ 0.005 | -0.277 (3.089), +0.000 |
| Simulated communication at common T = 6: coef (SE), ΔR² | negative, ≤ 0.005 | -0.336 (0.839), +0.005 |
| Simulated communication at common T = 8: coef (SE), ΔR² | negative, ≤ 0.005 | -0.243 (0.488), +0.007 |
| corr(simulated communication at own T, authors' series) | 0.99 | 1.000 |
| Points of take-up per SD of communication (paper spec) | 3.5 to 3.9 | 3.5 |
| Points of take-up per SD of diffusion (paper spec) | 3.5 to 3.9 | 3.9 |
| Points per SD of dc_own_relative (+ exposure) | about 2 | 2.2 [0.132 (0.052)] |
| Points per SD of eigenvector_relative (+ exposure) | about 2 | 2.0 [0.101 (0.041)] |
| Points per SD of dc_common_relative (+ exposure) | about 2 | 2.1 [0.128 (0.053)] |
| corr(leaders' eigenvector centrality, 1/sqrt(households)) | 0.76 | 0.758 |
| Drop the 2-month village: communication (R²) | unchanged | 0.804 (0.349) (0.410) |
| Drop the 2-month village: communication at T = 6 | unchanged | -0.334 (0.840) |
| Drop the 2-month village: eigenvector + exposure R² | unchanged | 0.464 |
