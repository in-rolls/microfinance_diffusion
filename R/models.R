# Village-level regressions.
#
# OLS of take-up on centrality and the paper's five controls, as in the authors'
# makeScienceTable3.do. Standard errors are HC1 (Stata's `robust`) with
# t(n - k) tails, as Stata reports them; HC3 is the small-sample check.

fit_ols <- function(data, regressors, outcome = "mf", type = "HC1") {
  formula <- stats::reformulate(c(regressors, controls), response = outcome)
  model <- stats::lm(formula, data = data)
  vcov <- sandwich::vcovHC(model, type = type)
  estimate <- stats::coef(model)
  se <- sqrt(diag(vcov))
  df <- stats::df.residual(model)
  terms <- tibble::tibble(
    term = names(estimate), estimate = unname(estimate), se = unname(se),
    t = estimate / se, p = 2 * stats::pt(-abs(estimate / se), df), df = df
  )
  summary <- summary(model)
  leverage <- stats::hatvalues(model)
  list(
    terms = terms, r2 = summary$r.squared, adj_r2 = summary$adj.r.squared,
    loo_rmse = sqrt(mean((stats::residuals(model) / (1 - leverage))^2)),
    n = stats::nobs(model)
  )
}

term_of <- function(fit, name) fit$terms[fit$terms$term == name, ]

# The fit's statistics for one term, in one row.
summarize_fit <- function(fit, name, label) {
  row <- if (is.null(name)) tibble::tibble(estimate = NA_real_, se = NA_real_, p = NA_real_) else term_of(fit, name)
  exposure_term <- term_of(fit, "trimesters")
  has_exposure <- nrow(exposure_term) > 0
  tibble::tibble(
    label = label, estimate = row$estimate, se = row$se, p = row$p,
    exposure = if (has_exposure) exposure_term$estimate else NA_real_,
    exposure_se = if (has_exposure) exposure_term$se else NA_real_,
    r2 = fit$r2, adj_r2 = fit$adj_r2, loo_rmse = fit$loo_rmse, n = fit$n
  )
}

# p-values under HC1 and HC3, and the extremes from dropping one village at a time.
sensitivity <- function(data, regressors, name) {
  drops <- purrr::map_dfr(data$village, \(v) {
    term_of(fit_ols(data[data$village != v, ], regressors), name) |>
      dplyr::mutate(dropped = v)
  })
  worst <- drops[which.max(drops$p), ]
  tibble::tibble(
    estimate = term_of(fit_ols(data, regressors), name)$estimate,
    p_hc1 = term_of(fit_ols(data, regressors), name)$p,
    p_hc3 = term_of(fit_ols(data, regressors, type = "HC3"), name)$p,
    p_drop_max = worst$p, p_drop_village = worst$dropped,
    estimate_drop_min = min(drops$estimate), estimate_drop_max = max(drops$estimate)
  )
}
