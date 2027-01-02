source("scripts/00_config.R")
for (module in c("data.R", "centrality.R", "simulate.R", "models.R", "paper.R")) {
  source(project_file("R", module))
}
for (path in c(derived_dir, table_dir, figure_dir)) {
  dir.create(path, recursive = TRUE, showWarnings = FALSE)
}
stages <- c("01_prepare_data.R", "02_estimate.R", "02_outreach.R", "03_figures.R", "04_tables.R")
only <- Sys.getenv("STAGES")
if (nzchar(only)) stages <- stages[stages %in% strsplit(only, ",")[[1]]]
for (stage in stages) {
  message("Running ", stage)
  sys.source(project_file("scripts", stage), envir = new.env(parent = globalenv()))
}
