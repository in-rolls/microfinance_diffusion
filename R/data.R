# Loaders for the authors' replication package (datav4.0).

# Both vectors are copied from GMMDiffusion/Main_models_1_3.m. TMonths is the
# number of months BSS had operated in each village by the end of the take-up
# data. The Stata files carry it only implicitly, as each village's last
# observed trimester in panel.dta.
villages <- c(
  1:4, 6, 9, 12, 15, 19:21, 23:25, 29, 31:33, 36, 39, 42, 43, 45:48, 50:52, 55,
  57, 59, 60, 62, 64, 65, 67, 68, 70:73, 75
)
months_exposed <- c(
  31, 35, 15, 35, 13, 2, 32, 5, 31, 35, 31, 29, 19, 22, 25, 25, 23, 23, 24, 25,
  26, 24, 17, 16, 17, 13, 19, 20, 20, 19, 22, 14, 12, 15, 10, 19, 18, 18, 19, 19,
  19, 17, 17
)
stopifnot(length(villages) == 43, length(months_exposed) == 43)

# The authors' period count (Main_models_1_3.m): trimesters, plus the period in
# which leaders are informed.
trimesters <- function(months) ceiling(months / 4) + 1

controls <- c("numHH", "savings", "shgparticipate", "fracGM_survey", "fractionLeaders")

read_cross_section <- function() {
  haven::read_dta(file.path(stata_dir, "cross_sectional.dta")) |>
    haven::zap_labels() |>
    dplyr::mutate(village = as.integer(village), numHH = as.numeric(numHH))
}

# Empirical take-up after each trimester, one column per trimester.
read_panel_takeup <- function() {
  haven::read_dta(file.path(stata_dir, "panel.dta")) |>
    haven::zap_labels() |>
    dplyr::transmute(village = as.integer(village), t = as.integer(t), takeup = dynamicMF_empirical) |>
    tidyr::pivot_wider(names_from = t, values_from = takeup, names_prefix = "mf_p")
}

adjacency_cache <- new.env()

# Household network, leader flags, take-up and covariates for the k-th village.
# adjacencymatrix.mat is already restricted to each village's giant component;
# the CSVs cover all households, so they are subset with the inGiant flags, as
# the Matlab code does.
read_village <- function(k) {
  if (is.null(adjacency_cache$x)) {
    adjacency_cache$x <- R.matlab::readMat(file.path(network_dir, "adjacencymatrix.mat"))$X
  }
  v <- villages[k]
  adjacency <- unname(as.matrix(adjacency_cache$x[[k]][[1]]))
  read_flag <- \(name) as.matrix(utils::read.table(file.path(network_dir, paste0(name, v, ".csv"))))
  giant <- read_flag("inGiant")[, 1] == 1
  leader <- read_flag("HHhasALeader")[, 2] == 1
  takeup <- read_flag("MF")[, 1] == 1
  covariates <- read_flag("hhcovariates")[, 1:6]
  stopifnot(nrow(adjacency) == sum(giant), isSymmetric(adjacency))
  list(
    adjacency = adjacency, leader = leader[giant], takeup = takeup[giant],
    covariates = covariates[giant, , drop = FALSE]
  )
}
