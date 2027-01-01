project_root <- rprojroot::find_root(rprojroot::has_file("DESCRIPTION"))
project_file <- function(...) file.path(project_root, ...)
raw_dir <- project_file("data", "raw")
derived_dir <- project_file("data", "derived")
table_dir <- project_file("tabs")
figure_dir <- project_file("figs")
package_dir <- file.path(raw_dir, "datav4.0")
stata_dir <- file.path(package_dir, "Stata Replication", "data")
network_dir <- file.path(package_dir, "Matlab Replication", "India Networks")

# The authors' package (Harvard Dataverse doi:10.7910/DVN/U3BIHX, CC0). Dataverse
# gates it behind a guestbook form; Jackson's website serves the same archive
# without one. CI fetches an unmodified copy from this repository's data-v4.0
# release because Stanford refuses GitHub's runners.
package_url <- "https://web.stanford.edu/~jacksonm/diffusion-science-data.zip"
package_zip <- project_file("data", "diffusion-science-data.zip")
package_sha256 <- "f79fe1fee323fe868eb6a666fe651bbbc51e97241733113a1f2f2c2838398433"
# The individual-level matrices unpack to 1.9 GB and are not used.
package_members <- c("datav4.0/README.pdf", "datav4.0/Stata Replication/", "datav4.0/Matlab Replication/")

common_t <- 6
sweep <- 1:11
horizons <- 2:10
periods <- 1:5
simulations <- 1000
simulation_seeds <- c(first = 20130726, second = 20130727)
placebo_draws <- 2000
placebo_seed <- 20130726

# The paper's Table 3, columns 1 and 2, as printed.
paper_table3 <- tibble::tribble(
  ~measure, ~estimate, ~se, ~r2,
  "communication_centrality_leader", 0.766, 0.335, 0.406,
  "diffusion_centrality_leader", 0.022, 0.007, 0.442
)

# The supplement's Table S7 (web.stanford.edu/~arungc/BCDJ.SM.pdf, p. 18): the
# correlation of leaders' diffusion centrality at q = q_scale / lambda_1 and
# T = t_scale * T with the main-text values. Rows are q scales, columns T scales.
robustness_scales <- c(0.25, 0.5, 0.75, 1, 1.25, 1.5, 1.75, 2)
paper_table_s7 <- matrix(
  c(
    0.9768, 0.9812, 0.9818, 0.9819, 0.9819, 0.9819, 0.9819, 0.9819,
    0.9813, 0.9897, 0.9918, 0.9924, 0.9926, 0.9927, 0.9928, 0.9928,
    0.9841, 0.9946, 0.9975, 0.9985, 0.9990, 0.9992, 0.9993, 0.9993,
    0.9858, 0.9970, 0.9996, 1.0000, 0.9996, 0.9991, 0.9983, 0.9978,
    0.9869, 0.9983, 0.9999, 0.9994, 0.9978, 0.9962, 0.9946, 0.9935,
    0.9877, 0.9989, 0.9997, 0.9985, 0.9962, 0.9944, 0.9925, 0.9915,
    0.9883, 0.9992, 0.9993, 0.9977, 0.9952, 0.9934, 0.9916, 0.9906,
    0.9888, 0.9994, 0.9990, 0.9972, 0.9946, 0.9929, 0.9911, 0.9902
  ),
  nrow = 8, byrow = TRUE, dimnames = list(q = robustness_scales, t = robustness_scales)
)

figure_sizes <- list(exposure = c(width = 6.5, height = 3.1), panel = c(width = 6.5, height = 3.4))
figure_dpi <- 180
reference_color <- "grey60"
point_color <- "grey20"
