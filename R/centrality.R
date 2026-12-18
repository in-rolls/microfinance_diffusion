# Network centralities of the leaders.

# Diffusion centrality (paper, Eq. 5): DC(g, q, T) = sum_{t = 1..T} (q g)^t 1,
# with q = 1 / largest eigenvalue of g. Returns one vector per horizon in
# `horizons`, sharing the matrix powers.
diffusion_centrality <- function(adjacency, horizons) {
  q <- 1 / eigen(adjacency, symmetric = TRUE, only.values = TRUE)$values[1]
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
