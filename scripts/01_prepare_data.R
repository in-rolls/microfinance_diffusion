# Fetch and verify the authors' package, then compute leaders' centralities.

if (!file.exists(package_zip)) {
  utils::download.file(package_url, package_zip, mode = "wb", headers = c(`User-Agent` = "Mozilla/5.0"))
}
digest <- digest::digest(package_zip, algo = "sha256", file = TRUE)
if (digest != package_sha256) stop("Checksum mismatch for ", package_zip, ": ", digest)
members <- utils::unzip(package_zip, list = TRUE)$Name
members <- members[Reduce(`|`, lapply(package_members, \(m) startsWith(members, m)))]
utils::unzip(package_zip, files = members, exdir = raw_dir)

centralities <- purrr::map_dfr(seq_along(villages), \(k) leader_centralities(k, sweep))
write_result(centralities, "centralities.csv")

scaled <- lapply(seq_along(villages), scaled_diffusion, scales = robustness_scales)
write_result(purrr::map_dfr(scaled, "leader_means"), "scaled_t.csv")
# A village whose leaders all share one score has no within-village correlation.
table_s7 <- purrr::map_dfr(scaled, "correlations") |>
  dplyr::summarise(
    villages = sum(!is.na(correlation)), correlation = mean(correlation, na.rm = TRUE),
    .by = c(q_scale, t_scale)
  )
write_result(table_s7, "table_s7.csv")
