# Regressions in the note

OLS, N = 43, the paper's five controls in every row. HC1 standard errors with t(n - k) p-values, as Stata reports `robust`. Rows without a stated T use the authors' series. LOO RMSE: root mean squared error, in points of take-up, predicting each village from the other 42.

| Specification | Centrality coef. (SE) | p | Exposure coef. (SE) | R² | Adj. R² | LOO RMSE (pts) |
|---|---|---|---|---|---|---|
| Controls only |  |  |  | 0.267 | 0.168 | 8.42 |
| Communication centrality | 0.766 (0.335) | 0.028 |  | 0.406 | 0.307 | 8.12 |
| Diffusion centrality | 0.022 (0.007) | 0.003 |  | 0.442 | 0.349 | 7.73 |
| Eigenvector centrality | 1.721 (0.954) | 0.080 |  | 0.324 | 0.212 | 8.46 |
| Betweenness centrality | 3.824 (1.086) | 0.001 |  | 0.382 | 0.279 | 7.73 |
| Degree | -0.001 (0.002) | 0.656 |  | 0.269 | 0.147 | 8.50 |
| Exposure only |  |  | 0.019 (0.007) | 0.410 | 0.311 | 7.94 |
| Communication + exposure | 0.393 (0.674) | 0.563 | 0.011 (0.013) | 0.421 | 0.306 | 8.41 |
| Diffusion + exposure | 0.023 (0.016) | 0.152 | -0.001 (0.015) | 0.442 | 0.330 | 8.05 |
| Eigenvector + exposure | 1.583 (0.730) | 0.037 | 0.018 (0.006) | 0.458 | 0.350 | 7.82 |
| Betweenness + exposure | 2.906 (1.150) | 0.016 | 0.015 (0.007) | 0.472 | 0.366 | 7.53 |
| Communication, common T = 6 | -0.343 (0.833) | 0.683 |  | 0.272 | 0.150 | 8.66 |
| Diffusion, common T = 6 | 0.017 (0.019) | 0.399 |  | 0.279 | 0.159 | 8.64 |
| Communication, common T = 6, + exposure | -0.330 (0.711) | 0.645 | 0.019 (0.007) | 0.414 | 0.297 | 8.15 |
| Diffusion, common T = 6, + exposure | 0.021 (0.017) | 0.220 | 0.019 (0.007) | 0.429 | 0.315 | 8.03 |
| Diffusion relative to village mean + exposure | 0.132 (0.052) | 0.016 | 0.017 (0.006) | 0.471 | 0.365 | 7.70 |
| Diffusion relative, common T = 6, + exposure | 0.128 (0.053) | 0.022 | 0.018 (0.006) | 0.466 | 0.359 | 7.73 |
| Eigenvector relative to village mean + exposure | 0.101 (0.041) | 0.019 | 0.017 (0.006) | 0.464 | 0.357 | 7.75 |

## Sensitivity: small-sample errors and single villages

For rows with exposure, p and coefficients refer to the centrality measure; for 'Exposure only', to exposure.

| Specification | Coef. | p (HC1) | p (HC3) | Largest p dropping one village (village) | Coef. range dropping one village |
|---|---|---|---|---|---|
| Communication centrality | 0.766 | 0.028 | 0.054 | 0.089 (20) | 0.463 to 0.858 |
| Diffusion centrality | 0.022 | 0.003 | 0.007 | 0.021 (20) | 0.018 to 0.025 |
| Eigenvector centrality | 1.721 | 0.080 | 0.177 | 0.332 (20) | 0.883 to 2.271 |
| Betweenness centrality | 3.824 | 0.001 | 0.019 | 0.077 (20) | 2.655 to 4.276 |
| Degree | -0.001 | 0.656 | 0.686 | 0.977 (42) | -0.002 to -0.000 |
| Exposure only | 0.019 | 0.012 | 0.025 | 0.029 (12) | 0.015 to 0.022 |
| Communication + exposure | 0.393 | 0.563 | 0.645 | 0.836 (4) | -0.274 to 0.695 |
| Diffusion + exposure | 0.023 | 0.152 | 0.286 | 0.458 (20) | 0.012 to 0.036 |
| Eigenvector + exposure | 1.583 | 0.037 | 0.108 | 0.180 (20) | 1.030 to 2.034 |
| Betweenness + exposure | 2.906 | 0.016 | 0.061 | 0.172 (20) | 1.956 to 3.441 |
| Communication, common T = 6 | -0.343 | 0.683 | 0.712 | 0.992 (31) | -1.045 to 0.008 |
| Diffusion, common T = 6 | 0.017 | 0.399 | 0.492 | 0.805 (20) | 0.004 to 0.031 |
| Communication, common T = 6, + exposure | -0.330 | 0.645 | 0.684 | 0.904 (31) | -0.944 to -0.085 |
| Diffusion, common T = 6, + exposure | 0.021 | 0.220 | 0.321 | 0.481 (20) | 0.011 to 0.032 |
| Diffusion relative to village mean + exposure | 0.132 | 0.016 | 0.053 | 0.073 (20) | 0.097 to 0.157 |
| Diffusion relative, common T = 6, + exposure | 0.128 | 0.022 | 0.063 | 0.090 (20) | 0.093 to 0.153 |
| Eigenvector relative to village mean + exposure | 0.101 | 0.019 | 0.057 | 0.098 (29) | 0.075 to 0.120 |

## Numbers quoted in the text

| Quantity | Value |
|---|---|
| R² of log communication centrality on log T | 0.817 |
| R² of log diffusion centrality on log T | 0.853 |
| corr(communication centrality, months) | 0.828 |
| corr(diffusion centrality, T) | 0.915 |
| Mean take-up | 18.5% |
| Take-up points per trimester of exposure (SE) | 1.9 (0.7) |
| Exposure in months instead: coef (SE), R² | 0.005 (0.002), 0.415 |
| p-values, diffusion centrality at common T = 2..10 | 0.40 to 0.47 |
| Communication at common T = 4 (seed 1): coef (SE), ΔR² | -0.383 (3.057), +0.0005 |
| Communication at common T = 4 (seed 2): coef (SE), ΔR² | -0.143 (3.071), +0.0001 |
| Communication at common T = 6 (seed 1): coef (SE), ΔR² | -0.343 (0.833), +0.0049 |
| Communication at common T = 6 (seed 2): coef (SE), ΔR² | -0.316 (0.825), +0.0042 |
| Communication at common T = 8 (seed 1): coef (SE), ΔR² | -0.244 (0.485), +0.0070 |
| Communication at common T = 8 (seed 2): coef (SE), ΔR² | -0.237 (0.477), +0.0067 |
| Take-up points per SD of communication (paper's specification) | 3.5 |
| Take-up points per SD of diffusion (paper's specification) | 3.9 |
| Take-up points per SD of dc_own_relative (+ exposure) | 2.2 |
| Take-up points per SD of eigenvector_relative (+ exposure) | 2.0 |
| corr(eigenvector centrality, 1/sqrt(giant-component size)) | 0.758 |
| corr(eigenvector centrality, 1/sqrt(numHH)) | 0.736 |
