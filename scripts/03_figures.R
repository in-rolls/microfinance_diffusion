cross <- read_cross_section() |>
  dplyr::inner_join(read_result("centralities.csv"), by = "village")

cross <- dplyr::inner_join(cross, read_result("communication.csv"), by = "village")
stopifnot(nrow(cross) == 43, !anyDuplicated(cross$village))

scatter <- function(x, y, title, x_label, y_label) {
  ggplot2::ggplot(data.frame(x, y), ggplot2::aes(x, y)) +
    ggplot2::geom_smooth(method = "lm", formula = y ~ x, se = FALSE, color = reference_color, linewidth = 0.4) +
    ggplot2::geom_point(shape = 16, size = 1.6, color = point_color) +
    ggplot2::labs(title = title, x = x_label, y = y_label) +
    theme_paper() +
    ggplot2::theme(
      plot.title = ggplot2::element_text(size = 11, face = "bold"),
      axis.title = ggplot2::element_text(size = 10),
      panel.grid.major.x = ggplot2::element_line(color = "grey92", linewidth = 0.3)
    )
}

own <- scatter(
  cross$months, cross$communication_centrality_leader, "A   Village-specific horizon",
  "Months since BSS entered", "Leaders’ communication centrality"
)
common <- scatter(
  cross[[paste0("cc_t", common_t)]], 100 * cross$mf, paste0("B   Common horizon (T = ", common_t, ")"),
  "Simulated communication centrality", "Non-leader take-up (%)"
)
# Building the two grobs needs a graphics device even before ggsave opens its files.
grDevices::pdf(NULL)
exposure_plot <- grid::grobTree(
  grid::editGrob(ggplot2::ggplotGrob(own), name = "own", vp = grid::viewport(x = 0.25, width = 0.5)),
  grid::editGrob(ggplot2::ggplotGrob(common), name = "common", vp = grid::viewport(x = 0.75, width = 0.5))
)
grDevices::dev.off()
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
