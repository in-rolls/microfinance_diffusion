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

figure_sizes <- list(exposure = c(width = 5, height = 3.6), panel = c(width = 6.5, height = 3.4))
figure_dpi <- 180
reference_color <- "grey60"
point_color <- "grey20"
