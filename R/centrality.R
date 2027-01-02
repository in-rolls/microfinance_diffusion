# Network centralities of the leaders.

# Diffusion centrality (paper, Eq. 5): DC(g, q, T) = sum_{t = 1..T} (q g)^t 1,
# with q = q_scale / largest eigenvalue of g (the paper uses q_scale = 1).
# Returns one vector per horizon in `horizons`, sharing the matrix powers.
diffusion_centrality <- function(adjacency, horizons, q_scale = 1) {
  q <- q_scale / eigen(adjacency, symmetric = TRUE, only.values = TRUE)$values[1]
  walk <- rep(1, nrow(adjacency))
  total <- rep(0, nrow(adjacency))
  out <- list()
  for (t in seq_len(max(horizons))) {
    walk <- q * as.vector(adjacency %*% walk)
    total <- total + walk
    if (t %in% horizons) out[[as.character(t)]] <- total
  }
  out
}

# Unit-length leading eigenvector, as in the replication data.
eigenvector_centrality <- function(adjacency) {
  abs(eigen(adjacency, symmetric = TRUE)$vectors[, 1])
}

# Leaders' mean of each measure, and that mean relative to the village mean.
leader_centralities <- function(k, horizons) {
  net <- read_village(k)
  leader <- net$leader
  own_t <- trimesters(months_exposed[k])
  dc <- diffusion_centrality(net$adjacency, sort(union(horizons, own_t)))
  ev <- eigenvector_centrality(net$adjacency)
  at <- \(t) dc[[as.character(t)]]
  row <- tibble::tibble(
    village = villages[k], months = months_exposed[k], trimesters = own_t,
    households = nrow(net$adjacency), leaders = sum(leader),
    dc_own_t = mean(at(own_t)[leader]),
    dc_own_relative = mean(at(own_t)[leader]) / mean(at(own_t)),
    eigenvector = mean(ev[leader]),
    eigenvector_relative = mean(ev[leader]) / mean(ev)
  )
  for (t in horizons) {
    row[[paste0("dc_t", t)]] <- mean(at(t)[leader])
    row[[paste0("dc_rel_t", t)]] <- mean(at(t)[leader]) / mean(at(t))
  }
  row
}

# The supplement's robustness check (Table S7). For each q scale and T scale,
# the correlation across a village's leaders between diffusion centrality at
# (q_scale / lambda_1, round(t_scale * T)) and at the paper's (1 / lambda_1, T),
# averaged over villages; this definition reproduces the printed table. Also
# returns the leader mean and the original top leader's standing at the paper's q for every T scale.
scaled_diffusion <- function(k, scales) {
  net <- read_village(k)
  own_t <- trimesters(months_exposed[k])
  scaled_t <- pmax(1, round(scales * own_t))
  baseline <- diffusion_centrality(net$adjacency, own_t)[[as.character(own_t)]][net$leader]
  grid <- tidyr::expand_grid(q_scale = scales, t_scale = scales)
  grid$correlation <- unlist(lapply(scales, \(qs) {
    dc <- diffusion_centrality(net$adjacency, unique(scaled_t), qs)
    vapply(scaled_t, \(h) stats::cor(baseline, dc[[as.character(h)]][net$leader]), numeric(1))
  }))
  at_paper_q <- diffusion_centrality(net$adjacency, unique(scaled_t))
  top <- which.max(baseline)
  stopifnot(sum(baseline == max(baseline)) == 1)
  scores <- lapply(scaled_t, \(h) at_paper_q[[as.character(h)]][net$leader])
  list(
    correlations = dplyr::mutate(grid, village = villages[k], .before = 1),
    leader_means = tibble::tibble(
      village = villages[k], t_scale = scales, horizon = scaled_t,
      dc = vapply(scores, mean, numeric(1)),
      original_top_score = vapply(scores, \(x) x[top], numeric(1)),
      top_score = vapply(scores, max, numeric(1)),
      n_top = vapply(scores, \(x) sum(x == max(x)), integer(1))
    )
  )
}
