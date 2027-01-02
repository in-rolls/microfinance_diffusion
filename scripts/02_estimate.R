# Simulation, regressions, matched-horizon panel test and placebo.

cross <- read_cross_section()
centralities <- read_result("centralities.csv")

# Communication centrality takes about ten minutes for two seeds, so its output
# is a checkpoint: delete data/derived/communication.csv to rerun it.
communication_file <- file.path(derived_dir, "communication.csv")
if (!file.exists(communication_file)) {
  village_data <- lapply(seq_along(villages), read_village)
  runs <- lapply(names(simulation_seeds), \(run) {
    simulate_communication(village_data, simulation_seeds[[run]], horizons, simulations) |>
      dplyr::rename_with(\(x) paste0(x, if (run == "first") "" else "_s2"), -village)
  })
  write_result(dplyr::left_join(runs[[1]], runs[[2]], by = "village"), "communication.csv")
}
communication <- read_result("communication.csv")

data <- cross |>
  dplyr::inner_join(centralities, by = "village") |>
  dplyr::inner_join(communication, by = "village") |>
  dplyr::inner_join(read_panel_takeup(), by = "village")
stopifnot(nrow(data) == 43)

# Rebuilt series against the authors'.
validation <- dplyr::bind_rows(
  tibble::tibble(series = "diffusion", ours = data$dc_own_t, theirs = data$diffusion_centrality_leader),
  tibble::tibble(series = "eigenvector", ours = data$eigenvector, theirs = data$eigenvector_centrality_leader),
  tibble::tibble(series = "communication", ours = data$cc_own_t, theirs = data$communication_centrality_leader),
  tibble::tibble(series = "communication_s2", ours = data$cc_own_t_s2, theirs = data$communication_centrality_leader)
) |>
  dplyr::summarise(
    correlation = stats::cor(ours, theirs), mean_gap = mean(ours - theirs),
    max_gap = max(abs(ours - theirs)), above = sum(ours > theirs), n = dplyr::n(), .by = series
  )
write_result(validation, "validation.csv")

# Cross-section: the paper's specification and the exposure-aware ones.
specs <- tibble::tribble(
  ~block, ~label, ~measure, ~exposure,
  "paper", "Controls only", NA, FALSE,
  "paper", "Communication centrality", "communication_centrality_leader", FALSE,
  "paper", "Diffusion centrality", "diffusion_centrality_leader", FALSE,
  "paper", "Eigenvector centrality", "eigenvector_centrality_leader", FALSE,
  "paper", "Betweenness centrality", "between_centrality_leader", FALSE,
  "paper", "Degree", "degree_leader", FALSE,
  "exposure", "Exposure only", NA, TRUE,
  "exposure", "Communication", "communication_centrality_leader", TRUE,
  "exposure", "Diffusion", "diffusion_centrality_leader", TRUE,
  "exposure", "Eigenvector", "eigenvector_centrality_leader", TRUE,
  "exposure", "Betweenness", "between_centrality_leader", TRUE,
  "common", "Communication", paste0("cc_t", common_t), FALSE,
  "common", "Diffusion", paste0("dc_t", common_t), FALSE,
  "common", "Communication + exposure", paste0("cc_t", common_t), TRUE,
  "common", "Diffusion + exposure", paste0("dc_t", common_t), TRUE,
  "relative", "Diffusion, own T", "dc_own_relative", TRUE,
  "relative", paste0("Diffusion, T = ", common_t), paste0("dc_rel_t", common_t), TRUE,
  "relative", "Eigenvector", "eigenvector_relative", TRUE
)
regressors_of <- \(measure, exposure) c(if (!is.na(measure)) measure, if (exposure) "trimesters")
cross_section <- purrr::pmap_dfr(specs, \(block, label, measure, exposure) {
  fit <- fit_ols(data, regressors_of(measure, exposure))
  summarize_fit(fit, if (is.na(measure)) NULL else measure, label) |>
    dplyr::mutate(block = block, measure = measure, has_exposure = exposure, .before = 1)
})
write_result(cross_section, "cross_section.csv")

# Only the regression is refitted. All scores use the same deadline within a comparison.
errors <- purrr::map_dfr(horizons, function(t) {
  error <- function(prefix) fit_ols(data, c(paste0(prefix, t), "trimesters"))$loo_rmse
  data.frame(rounds = t, communication = error("cc_t"), diffusion = error("dc_t"))
})
write_result(errors, "prediction.csv")

with_term <- dplyr::filter(specs, !is.na(measure) | exposure)
sensitivity_rows <- purrr::pmap_dfr(with_term, \(block, label, measure, exposure) {
  sensitivity(data, regressors_of(measure, exposure), if (is.na(measure)) "trimesters" else measure) |>
    dplyr::mutate(block = block, label = label, .before = 1)
})
write_result(sensitivity_rows, "sensitivity.csv")

# The authors' robustness check scales each village's T, so T stays tied to
# exposure; the alternative gives every village the same T.
scaled_t <- read_result("scaled_t.csv")
horizon_fit <- function(frame, column) {
  fit <- fit_ols(frame, column)
  row <- term_of(fit, column)
  tibble::tibble(
    estimate = row$estimate, se = row$se, p = row$p, r2 = fit$r2,
    cor_exposure = stats::cor(frame[[column]], frame$trimesters)
  )
}
horizon_rows <- dplyr::bind_rows(
  purrr::map_dfr(robustness_scales, \(s) {
    frame <- dplyr::inner_join(data, dplyr::filter(scaled_t, t_scale == s), by = "village")
    dplyr::mutate(horizon_fit(frame, "dc"), rule = "scaled", value = s, .before = 1)
  }),
  purrr::map_dfr(horizons, \(t) {
    dplyr::mutate(horizon_fit(data, paste0("dc_t", t)), rule = "common", value = t, .before = 1)
  })
)
write_result(horizon_rows, "horizons.csv")

# Matched horizon: take-up after trimester t against centrality over T = t + 1
# (the authors' alignment: a village's last observed trimester is
# ceiling(months / 4) and its T is one more), and T = t as a check.
panel_measures <- c(
  communication = "cc_t%d", diffusion = "dc_t%d", diffusion_relative = "dc_rel_t%d",
  eigenvector = "eigenvector_centrality_leader", eigenvector_relative = "eigenvector_relative"
)
panel_rows <- function(offsets, full) {
  tidyr::expand_grid(t = periods, offset = offsets, measure = names(panel_measures)) |>
    purrr::pmap_dfr(\(t, offset, measure) {
      pattern <- panel_measures[[measure]]
      column <- if (grepl("%d", pattern, fixed = TRUE)) sprintf(pattern, t + offset) else pattern
      outcome <- paste0("mf_p", t)
      subset <- data[!is.na(data[[outcome]]), ]
      if (full) subset <- subset[subset$months >= 4 * t, ]
      if (!column %in% names(subset)) {
        return(NULL)
      }
      hc1 <- term_of(fit_ols(subset, column, outcome), column)
      hc3 <- term_of(fit_ols(subset, column, outcome, type = "HC3"), column)
      tibble::tibble(
        t = t, offset = offset, measure = measure, n = nrow(subset),
        estimate = hc1$estimate, se = hc1$se, p_hc1 = hc1$p, p_hc3 = hc3$p,
        sd = stats::sd(subset[[column]]), df = hc1$df
      )
    })
}
write_result(panel_rows(c(1, 0), FALSE), "panel.csv")
write_result(panel_rows(1, TRUE), "panel_full.csv")

# Placebo: random households in place of the leaders, as many per village, with
# diffusion centrality at the village's own T.
set.seed(placebo_seed)
household_dc <- lapply(seq_along(villages), \(k) {
  own_t <- trimesters(months_exposed[k])
  diffusion_centrality(read_village(k)$adjacency, own_t)[[as.character(own_t)]]
})
draws <- vapply(seq_len(placebo_draws), \(i) {
  vapply(seq_along(villages), \(k) mean(sample(household_dc[[k]], data$leaders[k])), numeric(1))
}, numeric(length(villages)))
placebo_fit <- function(score, with_controls) {
  frame <- dplyr::mutate(data, score = score)
  regressors <- if (with_controls) c("score", controls) else "score"
  model <- stats::lm(stats::reformulate(regressors, response = "mf"), data = frame)
  estimate <- stats::coef(model)[["score"]]
  t <- estimate / sqrt(sandwich::vcovHC(model, type = "HC1")["score", "score"])
  c(t = t, p = 2 * stats::pt(-abs(t), stats::df.residual(model)))
}
placebo <- purrr::map_dfr(c(none = FALSE, paper = TRUE), \(with_controls) {
  random <- apply(draws, 2, placebo_fit, with_controls = with_controls)
  leaders <- placebo_fit(data$dc_own_t, with_controls)
  tibble::tibble(
    controls = with_controls,
    share_significant = mean(random["p", ] < 0.05 & random["t", ] > 0),
    median_t = stats::median(random["t", ]), leaders_t = leaders[["t"]],
    percentile = mean(random["t", ] < leaders[["t"]]), share_beating = mean(random["t", ] >= leaders[["t"]])
  )
})
write_result(placebo, "placebo.csv")

# Quantities quoted in the text that are not cells of a table.
r2_of <- \(y, x) summary(stats::lm(y ~ x))$r.squared
base_r2 <- fit_ols(data, character())$r2
per_sd <- \(measure, extra = character()) {
  term_of(fit_ols(data, c(measure, extra)), measure)$estimate * stats::sd(data[[measure]])
}
first_period <- stats::lm(stats::reformulate(c("trimesters", controls), response = "mf_p1"), data = data)
last_panel <- vapply(seq_len(nrow(data)), function(i) {
  data[[paste0("mf_p", ceiling(data$months[i] / 4))]][i]
}, numeric(1))
quantities <- c(
  mean_absolute_gap_pp = 100 * mean(abs(last_panel - data$mf)),
  r2_log_communication = r2_of(log(data$communication_centrality_leader), log(data$trimesters)),
  r2_log_diffusion = r2_of(log(data$diffusion_centrality_leader), log(data$trimesters)),
  cor_communication_months = stats::cor(data$communication_centrality_leader, data$months),
  cor_diffusion_t = stats::cor(data$diffusion_centrality_leader, data$trimesters),
  cor_first_period_t = stats::cor(data$mf_p1, data$trimesters),
  mean_first_period = mean(data$mf_p1),
  mean_takeup = mean(data$mf),
  mean_t = mean(data$trimesters),
  months_min = min(data$months), months_max = max(data$months),
  t_min = min(data$trimesters), t_max = max(data$trimesters),
  common_cc_r2_gain_max = max(purrr::map_dbl(c(4, 6, 8), \(t) {
    max(fit_ols(data, paste0("cc_t", t))$r2, fit_ols(data, paste0("cc_t", t, "_s2"))$r2) - base_r2
  })),
  common_cc_estimate_max = max(purrr::map_dbl(c(4, 6, 8), \(t) {
    max(
      term_of(fit_ols(data, paste0("cc_t", t)), paste0("cc_t", t))$estimate,
      term_of(fit_ols(data, paste0("cc_t", t, "_s2")), paste0("cc_t", t, "_s2"))$estimate
    )
  })),
  common_cc_s2 = term_of(fit_ols(data, paste0("cc_t", common_t, "_s2")), paste0("cc_t", common_t, "_s2"))$estimate,
  sd_effect_communication = per_sd("communication_centrality_leader"),
  sd_effect_diffusion = per_sd("diffusion_centrality_leader"),
  sd_effect_dc_relative = per_sd("dc_own_relative", "trimesters"),
  sd_effect_ev_relative = per_sd("eigenvector_relative", "trimesters"),
  cor_eigenvector_size = stats::cor(data$eigenvector_centrality_leader, 1 / sqrt(data$households)),
  cor_eigenvector_numhh = stats::cor(data$eigenvector_centrality_leader, 1 / sqrt(data$numHH)),
  first_period_t_p = summary(first_period)$coefficients["trimesters", "Pr(>|t|)"],
  village20_months = data$months[data$village == 20],
  village20_takeup = data$mf[data$village == 20]
)
write_result(tibble::enframe(quantities), "quantities.csv")
