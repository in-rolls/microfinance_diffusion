cross <- read_cross_section() |>
  dplyr::inner_join(read_result("centralities.csv"), by = "village")

# Leaders' communication centrality (authors' series) against months of exposure.
exposure_plot <- ggplot2::ggplot(cross, ggplot2::aes(months, communication_centrality_leader)) +
  ggplot2::geom_smooth(method = "lm", formula = y ~ x, se = FALSE, color = reference_color, linewidth = 0.4) +
  ggplot2::geom_point(shape = 16, size = 1.6, color = point_color) +
  ggplot2::scale_x_continuous(breaks = seq(0, 35, 5)) +
  ggplot2::labs(x = "Months since BSS entered the village", y = "Leaders' communication centrality") +
  theme_paper() +
  ggplot2::theme(panel.grid.major.x = ggplot2::element_line(color = "grey92", linewidth = 0.3))
save_evidence(exposure_plot, "exposure")

# Take-up after trimester t against centrality over the matching horizon, in
# take-up points per standard deviation of the measure.
measure_labels <- c(
  communication = "Communication centrality", diffusion = "Diffusion centrality",
  eigenvector_relative = "Eigenvector centrality, relative to village"
)
panel <- read_result("panel.csv") |>
  dplyr::filter(offset == 1, measure %in% names(measure_labels)) |>
  dplyr::mutate(
    margin = stats::qt(0.975, df) * se,
    effect = 100 * estimate * sd, lower = 100 * (estimate - margin) * sd, upper = 100 * (estimate + margin) * sd,
    measure = factor(measure_labels[measure], levels = measure_labels),
    period = factor(paste0(t, "\n(", n, ")"), levels = unique(paste0(t, "\n(", n, ")")))
  )
panel_plot <- ggplot2::ggplot(panel, ggplot2::aes(period, effect)) +
  geom_zero() +
  geom_estimate(color = point_color) +
  ggplot2::facet_wrap(~measure, nrow = 1) +
  ggplot2::labs(
    x = "Trimesters since BSS entered (villages observed)",
    y = "Take-up, percentage points per SD"
  ) +
  theme_paper()
save_evidence(panel_plot, "panel")
