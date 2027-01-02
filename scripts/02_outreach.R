# What would five introductions buy under the fitted information model?
# Hold rankings fixed across deadlines so changes reflect time to spread.
set.seed(20270101)
draws <- simulations
networks <- lapply(seq_along(villages), read_village)
beta <- takeup_logit(networks)

compare_outreach <- function(v, village) {
  n <- nrow(v$adjacency)
  ties <- Matrix::Matrix(v$adjacency, sparse = TRUE)
  p <- stats::plogis(beta[1] + as.vector(v$covariates %*% beta[-1]))
  degree <- rowSums(v$adjacency)
  dc <- diffusion_centrality(v$adjacency, common_t)[[1]]

  # Draw willingness once. In the information model, the decision at first
  # exposure is independent of who supplied the news and when it arrived.
  willing <- matrix(stats::runif(n * draws), n) < p
  log_miss <- log1p(-q_nonparticipant) + willing * (log1p(-q_participant) - log1p(-q_nonparticipant))
  news <- lapply(seq_len(common_t - 1L), function(t) matrix(stats::runif(n * draws), n))
  random <- replicate(draws, sample.int(n, 12L))
  top <- function(score) replicate(draws, order(-score, stats::runif(n))[1:5])
  strategies <- list(
    random5 = random[1:5, ], random10 = random[1:10, ], random11 = random[1:11, ], random12 = random,
    leaders = replicate(draws, sample(which(v$leader), 5L)), degree = top(degree), diffusion = top(dc)
  )
  purrr::imap_dfr(strategies, function(seeds, method) {
    known <- matrix(FALSE, n, draws)
    known[cbind(as.vector(seeds), rep(seq_len(draws), each = nrow(seeds)))] <- TRUE
    stopifnot(all(colSums(known) == nrow(seeds)))
    result <- vector("list", length(news))
    for (t in seq_along(news)) {
      # Each informed neighbor independently tries again each round.
      chance <- -expm1(as.matrix(ties %*% (known * log_miss)))
      known <- known | news[[t]] < chance
      result[[t]] <- data.frame(
        village, n, method, contacts = nrow(seeds), rounds = t,
        informed = sum(known) / draws, enrolled = sum(known & willing) / draws
      )
    }
    dplyr::bind_rows(result)
  })
}
out <- purrr::map2_dfr(networks, villages, compare_outreach)
write_result(out, "outreach.csv")
