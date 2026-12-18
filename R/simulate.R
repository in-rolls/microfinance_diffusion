# Leaders' communication centrality, simulated from the paper's model.
#
# Communication centrality of a household is the share of the other households
# that participate when it alone is first informed, simulating the information
# model with the paper's estimates (qN = 0.05, qP = 0.35; Table 1). The authors
# ship the series but not the code that produced it, so this ports their
# GMMDiffusion/diffusion_model.m to a single seed:
#
# 1. Newly informed households take up with a logit probability in their own
#    covariates (coefficients from a logit of leaders' take-up, as glmfit there).
# 2. Every household informed so far tells each neighbor, with probability qP
#    if it participates and qN if not, and keeps doing so in later periods.
#
# The seed's own take-up is left out: counting it adds about p_seed / N, which
# the correlation with the authors' series hides but which shows as an upward
# gap at short horizons (village 9, T = 2: 0.0029 with the seed against the
# authors' 0.0019; 0.0019 without it).

q_nonparticipant <- 0.05
q_participant <- 0.35

# Pooled logit of leaders' take-up on the six household covariates.
takeup_logit <- function(village_data) {
  x <- do.call(rbind, lapply(village_data, \(v) v$covariates[v$leader, , drop = FALSE]))
  y <- unlist(lapply(village_data, \(v) v$takeup[v$leader]))
  stats::coef(stats::glm(y ~ x, family = stats::binomial()))
}

# Mean share of non-seed households participating after each period.
participation_path <- function(adjacency, p_takeup, seed, periods, simulations) {
  n <- nrow(adjacency)
  p_matrix <- matrix(p_takeup, simulations, n, byrow = TRUE)
  informed <- matrix(FALSE, simulations, n)
  informed[, seed] <- TRUE
  informed_before <- participant <- matrix(FALSE, simulations, n)
  path <- numeric(periods)
  for (t in seq_len(periods)) {
    newly <- informed & !informed_before
    participant <- participant | (newly & matrix(stats::runif(simulations * n), simulations) < p_matrix)
    informed_before <- informed_before | informed
    q <- ifelse(participant, q_participant, q_nonparticipant) * informed
    # A household stays uninformed only if every informed neighbor fails.
    log_miss <- as.matrix(log1p(-q) %*% adjacency)
    reached <- matrix(stats::runif(simulations * n), simulations) < -expm1(log_miss)
    informed <- informed_before | reached
    path[t] <- mean(rowSums(participant) - participant[, seed]) / (n - 1)
  }
  path
}

# Leaders' mean communication centrality at each village's own T and at every
# horizon in `horizons`, from one set of simulated paths per leader.
simulate_communication <- function(village_data, seed, horizons, simulations) {
  set.seed(seed)
  betas <- takeup_logit(village_data)
  rows <- lapply(seq_along(village_data), \(k) {
    v <- village_data[[k]]
    p_takeup <- stats::plogis(betas[1] + as.vector(v$covariates %*% betas[-1]))
    own_t <- trimesters(months_exposed[k])
    sparse <- Matrix::Matrix(v$adjacency, sparse = TRUE)
    paths <- vapply(
      which(v$leader),
      \(node) participation_path(sparse, p_takeup, node, max(own_t, horizons), simulations),
      numeric(max(own_t, horizons))
    )
    path <- rowMeans(paths)
    message("seed ", seed, ", village ", villages[k], ": ", round(path[own_t], 4))
    stats::setNames(
      c(villages[k], path[own_t], path[horizons]),
      c("village", "cc_own_t", paste0("cc_t", horizons))
    )
  })
  dplyr::as_tibble(do.call(rbind, rows))
}
