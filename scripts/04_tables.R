cross_section <- read_result("cross_section.csv")
sensitivity_rows <- read_result("sensitivity.csv")
panel <- read_result("panel.csv")
placebo <- read_result("placebo.csv")
validation <- read_result("validation.csv")
quantities <- read_result("quantities.csv") |> tibble::deframe()

block_labels <- c(
  paper = "Paper's specification (Table 3)",
  exposure = "With trimesters of exposure",
  common = paste0("Common horizon, T = ", common_t),
  relative = "Relative to the village mean, with exposure"
)
# Row groups for kableExtra::pack_rows, in table order.
groups_of <- function(blocks) {
  runs <- rle(blocks)
  ends <- cumsum(runs$lengths)
  purrr::pmap(list(runs$values, ends - runs$lengths + 1, ends), \(b, from, to) {
    list(label = block_labels[[b]], from = from, to = to)
  })
}

# The authors' robustness check against a common horizon.
horizons_result <- read_result("horizons.csv")
horizon_rows <- horizons_result |>
  dplyr::transmute(
    Horizon = dplyr::if_else(
      rule == "scaled",
      dplyr::if_else(value == 1, "$T$ (the paper)", paste0("$", num(value, 2), " \\times T$")),
      paste0("$T = ", value, "$")
    ),
    Cor = num(cor_exposure, 2), Coef = with_se(estimate, se), p = num(p), R2 = num(r2)
  )
write_kable(
  horizon_rows, file.path(table_dir, "horizons.tex"), "lrrrr",
  c("Horizon", "Corr.\\ with exposure", "Coef. (SE)", "$p$", "$R^2$"),
  groups = list(
    list(label = "Authors' check: each village's own $T$, scaled", from = 1, to = length(robustness_scales)),
    list(
      label = "The same $T$ for every village",
      from = length(robustness_scales) + 1, to = nrow(horizon_rows)
    )
  )
)

table_s7 <- read_result("table_s7.csv")
s7_ours <- matrix(table_s7$correlation, nrow = length(robustness_scales), byrow = TRUE)
stopifnot(
  identical(unique(table_s7$q_scale), robustness_scales), identical(unique(table_s7$t_scale), robustness_scales)
)
s7_rows <- tibble::as_tibble(matrix(num(as.vector(s7_ours), 4), nrow = nrow(s7_ours)), .name_repair = "minimal")
names(s7_rows) <- num(robustness_scales, 2)
s7_rows <- dplyr::bind_cols(tibble::tibble(q = num(robustness_scales, 2)), s7_rows)
write_kable(
  s7_rows, file.path(table_dir, "table_s7.tex"), paste0("l", strrep("r", length(robustness_scales))),
  c("Scale of $q$", num(robustness_scales, 2)),
  header_above = c(" " = 1, "Scale of $T$" = length(robustness_scales))
)

# Rebuilt series and the paper's Table 3 against the authors' numbers.
series_labels <- c(
  diffusion = "Diffusion centrality, own T", eigenvector = "Eigenvector centrality",
  communication = "Communication centrality, own T (seed 1)",
  communication_s2 = "Communication centrality, own T (seed 2)"
)
validation_rows <- validation |>
  dplyr::mutate(series = factor(series, names(series_labels))) |>
  dplyr::arrange(series) |>
  dplyr::transmute(
    Series = series_labels[as.character(series)],
    Correlation = num(correlation, 4), `Mean gap` = num(mean_gap, 5), `Largest gap` = num(max_gap, 5),
    Above = paste0(above, "/", n)
  )
write_kable(
  validation_rows, file.path(table_dir, "validation.tex"), "lrrrr",
  c("Series", "Correlation", "Mean gap", "Largest gap", "Villages above")
)

table3_rows <- paper_table3 |>
  dplyr::left_join(dplyr::filter(cross_section, block == "paper"), by = "measure", suffix = c("_paper", "")) |>
  dplyr::transmute(
    Measure = label,
    Printed = with_se(estimate_paper, se_paper), Ours = with_se(estimate, se),
    `R2 printed` = num(r2_paper), `R2 ours` = num(r2)
  )
write_kable(
  table3_rows, file.path(table_dir, "table3.tex"), "lrrrr",
  c("Measure", "Printed", "Recomputed", "$R^2$ printed", "$R^2$ recomputed")
)

# Cross-section.
cross_rows <- cross_section |>
  dplyr::transmute(
    Specification = label,
    Centrality = with_se(estimate, se), p = dplyr::if_else(is.na(p), "", num(p)),
    Exposure = with_se(exposure, exposure_se), R2 = num(r2), Adj = num(adj_r2), Loo = num(100 * loo_rmse, 2)
  )
write_kable(
  cross_rows, file.path(table_dir, "cross_section.tex"), "lrrrrrr",
  c("", "Centrality (SE)", "$p$", "Exposure (SE)", "$R^2$", "Adj. $R^2$", "LOO RMSE"),
  groups = groups_of(cross_section$block)
)

sensitivity_out <- sensitivity_rows |>
  dplyr::transmute(
    Specification = label, Coef = num(estimate), Hc1 = num(p_hc1), Hc3 = num(p_hc3),
    Drop = paste0(num(p_drop_max), " (", p_drop_village, ")"),
    Range = paste0(num(estimate_drop_min), " to ", num(estimate_drop_max))
  )
write_kable(
  sensitivity_out, file.path(table_dir, "sensitivity.tex"), "lrrrrr",
  c("", "Coef.", "$p$, HC1", "$p$, HC3", "Largest $p$ (village)", "Coef. range"),
  groups = groups_of(sensitivity_rows$block),
  header_above = c(" " = 4, "Dropping one village" = 2)
)

# Matched horizon.
panel_labels <- c(
  communication = "Communication", diffusion = "Diffusion", diffusion_relative = "Diffusion, relative",
  eigenvector = "Eigenvector", eigenvector_relative = "Eigenvector, relative"
)
panel_table <- function(rows) {
  rows |>
    dplyr::mutate(measure = factor(measure, names(panel_labels))) |>
    dplyr::arrange(measure, t) |>
    # Communication centrality is a share of households, so its slopes run
    # larger; each measure keeps one precision across horizons.
    dplyr::mutate(digits = dplyr::if_else(measure == "communication", 2, 3)) |>
    dplyr::rowwise() |>
    dplyr::mutate(
      estimate_cell = with_se(estimate, se, digits),
      p_cell = paste0(num(p_hc1, 2), " / ", num(p_hc3, 2))
    ) |>
    dplyr::ungroup() |>
    dplyr::select(measure, t, estimate_cell, p_cell) |>
    tidyr::pivot_longer(c(estimate_cell, p_cell), names_to = "row") |>
    tidyr::pivot_wider(names_from = t, values_from = value) |>
    dplyr::mutate(
      Measure = dplyr::if_else(row == "estimate_cell", panel_labels[as.character(measure)], "\\quad $p$, HC1 / HC3")
    ) |>
    dplyr::select(Measure, dplyr::all_of(as.character(periods))) |>
    dplyr::mutate(dplyr::across(-Measure, \(x) tidyr::replace_na(x, "--")))
}
period_header <- \(rows) {
  counts <- dplyr::distinct(rows, t, n)
  c("", paste0(counts$t, " (", counts$n, ")"))
}
main_panel <- dplyr::filter(panel, offset == 1)
write_kable(
  panel_table(main_panel), file.path(table_dir, "panel.tex"), "lrrrrr", period_header(main_panel),
  header_above = c(" " = 1, "Trimester since entry (villages observed)" = 5)
)
full_panel <- read_result("panel_full.csv")
write_kable(
  panel_table(full_panel), file.path(table_dir, "panel_full.tex"), "lrrrrr", period_header(full_panel),
  header_above = c(" " = 1, "Trimester since entry (villages with at least four months per period)" = 5)
)
check_panel <- dplyr::filter(panel, offset == 0)
write_kable(
  panel_table(check_panel), file.path(table_dir, "panel_check.tex"), "lrrrrr", period_header(check_panel),
  header_above = c(" " = 1, "Trimester since entry (villages observed)" = 5)
)

placebo_rows <- placebo |>
  dplyr::transmute(
    Controls = dplyr::if_else(controls, "Paper's five", "None"),
    Significant = pct(share_significant), Median = num(median_t, 2), Leaders = num(leaders_t, 2),
    Percentile = num(100 * percentile, 1), Beating = pct(share_beating)
  )
write_kable(
  placebo_rows, file.path(table_dir, "placebo.tex"), "lrrrrr",
  c("Controls", "Significant", "Median $t$", "Leaders' $t$", "Leaders' pctile.", "Beat leaders")
)

# Numbers quoted in the text.
row_of <- \(block, label) cross_section[cross_section$block == block & cross_section$label == label, ]
sens_of <- \(block, label) sensitivity_rows[sensitivity_rows$block == block & sensitivity_rows$label == label, ]
panel_range <- \(m, column, ts = periods) {
  x <- main_panel[[column]][main_panel$measure == m & main_panel$t %in% ts]
  c(num(min(x), 2), num(max(x), 2))
}
comm <- row_of("paper", "Communication centrality")
diff <- row_of("paper", "Diffusion centrality")
diff_exp <- row_of("exposure", "Diffusion")
ev_exp <- row_of("exposure", "Eigenvector")
btw <- row_of("paper", "Betweenness centrality")
btw_exp <- row_of("exposure", "Betweenness")
exposure_only <- row_of("exposure", "Exposure only")
controls_only <- row_of("paper", "Controls only")
cc_common <- row_of("common", "Communication")
dc_rel <- row_of("relative", "Diffusion, own T")
ev_rel <- row_of("relative", "Eigenvector")
comm_drop <- sens_of("paper", "Communication centrality")
ev_exp_drop <- sens_of("exposure", "Eigenvector")
stopifnot(comm_drop$p_drop_village == 20, ev_exp_drop$p_drop_village == 20)
relative_sens <- dplyr::filter(sensitivity_rows, block == "relative")
validation_of <- \(s) validation[validation$series == s, ]
q <- quantities

scaled_main <- dplyr::filter(horizons_result, rule == "scaled", value >= 0.5)
scaled_quarter <- dplyr::filter(horizons_result, rule == "scaled", value == 0.25)
common_rows <- dplyr::filter(horizons_result, rule == "common")

rankings <- dplyr::filter(read_result("scaled_t.csv"), t_scale %in% c(0.75, 1.25))
switches <- dplyr::filter(rankings, original_top_score < top_score) |>
  dplyr::arrange(t_scale)
stopifnot(all(rankings$n_top == 1), identical(switches$t_scale, c(0.75, 1.25)))
shortfall <- 1 - switches$original_top_score / switches$top_score

last_diffusion <- dplyr::filter(full_panel, t == max(periods), measure == "diffusion")
pred <- read_result("prediction.csv")
baseline <- exposure_only$loo_rmse
stopifnot(identical(as.integer(pred$rounds), as.integer(horizons)))
outreach <- read_result("outreach.csv")
methods <- c("random5", "leaders", "diffusion", "degree", "random10", "random11", "random12")
reach <- outreach |>
  dplyr::filter(rounds %in% c(3, 5)) |>
  dplyr::summarise(
    informed = mean(informed), enrolled = mean(enrolled), .by = c(method, contacts, rounds)
  ) |>
  tidyr::pivot_wider(names_from = rounds, values_from = c(informed, enrolled)) |>
  dplyr::arrange(match(method, methods))
stopifnot(identical(reach$method, methods))
target <- reach$informed_5[reach$method == "diffusion"]
match_n <- min(reach$contacts[startsWith(reach$method, "random") & reach$informed_5 >= target])
saved <- match_n - reach$contacts[reach$method == "diffusion"]
reach$method <- c("Random", "Random leaders", "Diffusion centrality", "Most contacts", rep("Random", 3))
write_kable(
  dplyr::mutate(reach, dplyr::across(c(informed_3, informed_5, enrolled_3, enrolled_5), ~ num(.x, 1))),
  file.path(table_dir, "outreach.tex"), "llrrrr",
  c("Selection", "Invited", "Round 3", "Round 5", "Round 3", "Round 5"),
  header_above = c(" " = 2, "Informed" = 2, "Enrolled" = 2)
)
values <- c(
  horizonsImproved = sum(pred$communication < baseline | pred$diffusion < baseline),
  ccFixedError = num(100 * pred$communication[pred$rounds == common_t], 2),
  dcFixedError = num(100 * pred$diffusion[pred$rounds == common_t], 2),
  randomMatch = match_n, contactsSaved = saved, costThreshold = round(1576 / saved),
  nominationCost = num(1463 / 130, 2),
  panelGap = num(q[["mean_absolute_gap_pp"]], 2),
  fullDiffP = num(last_diffusion$p_hc1), fullDiffHcThree = num(last_diffusion$p_hc3),
  nVillages = 43,
  monthsMin = q[["months_min"]], monthsMax = q[["months_max"]], tMin = q[["t_min"]], tMax = q[["t_max"]],
  meanTakeup = num(100 * q[["mean_takeup"]], 1),
  meanFirstPeriod = num(100 * q[["mean_first_period"]], 1),
  rTwoLogComm = round(100 * q[["r2_log_communication"]]), rTwoLogDiff = round(100 * q[["r2_log_diffusion"]]),
  corCommMonths = num(q[["cor_communication_months"]], 2), corDiffT = num(q[["cor_diffusion_t"]], 2),
  corFirstPeriodT = num(q[["cor_first_period_t"]], 2), firstPeriodTp = num(q[["first_period_t_p"]], 2),
  exposurePts = num(100 * exposure_only$exposure, 1), exposurePtsSe = num(100 * exposure_only$exposure_se, 1),
  commCoef = num(comm$estimate), commSe = num(comm$se), commRTwo = num(comm$r2), commLoo = num(100 * comm$loo_rmse, 2),
  diffCoef = num(diff$estimate), diffSe = num(diff$se), diffRTwo = num(diff$r2), diffAdj = num(diff$adj_r2),
  diffLoo = num(100 * diff$loo_rmse, 2),
  diffExpCoef = num(diff_exp$estimate), diffExpSe = num(diff_exp$se), diffExpT = num(diff_exp$exposure),
  evExpRTwo = num(ev_exp$r2), evExpAdj = num(ev_exp$adj_r2), evExpLoo = num(100 * ev_exp$loo_rmse, 2),
  btwLoo = num(100 * btw$loo_rmse, 2), btwExpAdj = num(btw_exp$adj_r2), btwExpLoo = num(100 * btw_exp$loo_rmse, 2),
  exposureRTwo = num(exposure_only$r2),
  exposureLoo = num(100 * exposure_only$loo_rmse, 2), controlsRTwo = num(controls_only$r2),
  ccCommonCoef = num(cc_common$estimate, 2), ccCommonSe = num(cc_common$se, 2), ccCommonRTwo = num(cc_common$r2),
  ccCommonCoefSecond = num(q[["common_cc_s2"]], 2),
  ccCommonGainMax = num(q[["common_cc_r2_gain_max"]]),
  commonT = common_t,
  panelCommPMin = panel_range("communication", "p_hc1")[1], panelCommPMax = panel_range("communication", "p_hc1")[2],
  panelDiffPMin = panel_range("diffusion", "p_hc1")[1], panelDiffPMax = panel_range("diffusion", "p_hc1")[2],
  panelEvRelPMin = panel_range("eigenvector_relative", "p_hc1", 2:5)[1],
  panelEvRelPMax = panel_range("eigenvector_relative", "p_hc1", 2:5)[2],
  panelEvRelHcThreeMin = panel_range("eigenvector_relative", "p_hc3", 2:5)[1],
  panelEvRelHcThreeMax = panel_range("eigenvector_relative", "p_hc3", 2:5)[2],
  dcRelCoef = num(dc_rel$estimate), dcRelSe = num(dc_rel$se),
  evRelCoef = num(ev_rel$estimate), evRelSe = num(ev_rel$se),
  sdDcRel = num(100 * q[["sd_effect_dc_relative"]], 1), sdEvRel = num(100 * q[["sd_effect_ev_relative"]], 1),
  sdComm = num(100 * q[["sd_effect_communication"]], 1), sdDiff = num(100 * q[["sd_effect_diffusion"]], 1),
  relHcThreeMin = num(min(relative_sens$p_hc3), 3), relHcThreeMax = num(max(relative_sens$p_hc3), 3),
  relDropMin = num(min(relative_sens$p_drop_max), 2), relDropMax = num(max(relative_sens$p_drop_max), 2),
  villageTwentyMonths = q[["village20_months"]], villageTwentyTakeup = round(100 * q[["village20_takeup"]]),
  commDropTwentyP = num(comm_drop$p_drop_max), evExpDropTwentyP = num(ev_exp_drop$p_drop_max, 2),
  placeboNone = round(100 * placebo$share_significant[!placebo$controls]),
  placeboControls = round(100 * placebo$share_significant[placebo$controls]),
  placeboLeadersT = num(placebo$leaders_t[!placebo$controls], 2),
  placeboLeadersTControls = num(placebo$leaders_t[placebo$controls], 2),
  placeboPercentile = round(100 * placebo$percentile[!placebo$controls]),
  placeboPercentileControls = round(100 * placebo$percentile[placebo$controls]),
  placeboDraws = prettyNum(placebo_draws, big.mark = ","),
  ccCorrelation = num(validation_of("communication")$correlation, 4),
  ccMeanGap = num(validation_of("communication")$mean_gap, 5),
  ccAbove = validation_of("communication")$above,
  dcMaxGap = num(validation_of("diffusion")$max_gap, 4),
  corEvSize = num(q[["cor_eigenvector_size"]], 2), corEvNumhh = num(q[["cor_eigenvector_numhh"]], 2),
  simulations = prettyNum(simulations, big.mark = ","),
  sameTop = length(setdiff(rankings$village, switches$village)),
  shorterGap = pct(shortfall[1], 2), longerGap = pct(shortfall[2], 2),
  sSevenMaxGap = num(max(abs(s7_ours - paper_table_s7)), 4),
  scaledPMax = num(max(scaled_main$p), 3),
  scaledCorMin = num(min(scaled_main$cor_exposure), 2),
  scaledCorMax = num(max(scaled_main$cor_exposure), 2),
  scaledQuarterP = num(scaled_quarter$p, 2),
  scaledQuarterCor = num(scaled_quarter$cor_exposure, 2),
  commonCorMax = num(max(abs(common_rows$cor_exposure)), 2),
  commonPMin = num(min(common_rows$p), 2), commonPMax = num(max(common_rows$p), 2),
  meanT = num(q[["mean_t"]], 1)
)
write_macros(values, file.path(table_dir, "macros.tex"))
