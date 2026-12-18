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
