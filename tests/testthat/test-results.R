# Checks of the computed results against the authors' files and the paper.
source(rprojroot::find_root_file("scripts", "00_config.R", criterion = rprojroot::has_file("DESCRIPTION")))
for (module in c("data.R", "paper.R")) source(project_file("R", module))

cross_section <- read_result("cross_section.csv")
validation <- read_result("validation.csv")
centralities <- read_result("centralities.csv")

test_that("the paper's Table 3, columns 1 and 2, reproduces to the printed precision", {
  ours <- dplyr::inner_join(paper_table3, dplyr::filter(cross_section, block == "paper"), by = "measure")
  expect_equal(nrow(ours), 2)
  expect_equal(round(ours$estimate.y, 3), ours$estimate.x)
  expect_equal(round(ours$se.y, 3), ours$se.x)
  expect_equal(round(ours$r2.y, 3), ours$r2.x)
})

test_that("rebuilt diffusion and eigenvector centrality match the authors' series", {
  diffusion <- validation[validation$series == "diffusion", ]
  eigenvector <- validation[validation$series == "eigenvector", ]
  # The authors exported five significant digits.
  expect_lt(diffusion$max_gap, 5e-4)
  expect_lt(eigenvector$max_gap, 1e-5)
})

test_that("simulated communication centrality tracks the authors' with no systematic gap", {
  for (run in c("communication", "communication_s2")) {
    row <- validation[validation$series == run, ]
    expect_gt(row$correlation, 0.999)
    expect_lt(abs(row$mean_gap), 5e-4)
    expect_gt(row$above, 10)
    expect_lt(row$above, 33)
  }
})

test_that("the village list and exposure line up with the authors' panel", {
  panel <- read_panel_takeup()
  last <- apply(panel[, grep("^mf_p", names(panel))], 1, \(x) max(which(!is.na(x))) - 1)
  months <- stats::setNames(months_exposed, villages)[as.character(panel$village)]
  expect_equal(unname(last), unname(ceiling(months / 4)))
  expect_setequal(centralities$village, villages)
})

test_that("the supplement's Table S7 reproduces to within 0.001 in every cell", {
  table_s7 <- read_result("table_s7.csv")
  ours <- matrix(table_s7$correlation, nrow = length(robustness_scales), byrow = TRUE)
  expect_lt(max(abs(ours - paper_table_s7)), 0.001)
  expect_true(all(table_s7$villages == 43))
})

test_that("the horizon regressions recover the paper's estimate at the paper's T", {
  horizons_result <- read_result("horizons.csv")
  at_paper <- horizons_result[horizons_result$rule == "scaled" & horizons_result$value == 1, ]
  expect_equal(round(at_paper$estimate, 3), 0.022)
  expect_equal(round(at_paper$se, 3), 0.007)
  expect_equal(sort(horizons_result$value[horizons_result$rule == "common"]), horizons)
})

# An undefined macro already stops the manuscript build (-halt-on-error); this
# catches a defined macro whose value failed to compute.
test_that("no macro value is missing", {
  macros <- readLines(file.path(table_dir, "macros.tex"))[-1]
  values <- stringr::str_match(macros, "^\\\\newcommand\\{\\\\[A-Za-z]+\\}\\{(.*)\\}$")[, 2]
  expect_false(anyNA(values))
  expect_false(any(values %in% c("NA", "--", "", "Inf", "NaN")))
})

test_that("a recorded trimester need not cover four full months", {
  observed <- read_result("panel.csv")
  full <- read_result("panel_full.csv")
  panel <- read_panel_takeup()
  months <- months_exposed[match(panel$village, villages)]
  for (t in periods) {
    available <- !is.na(panel[[paste0("mf_p", t)]])
    expect_equal(unique(observed$n[observed$t == t]), sum(available))
    expect_equal(unique(full$n[full$t == t]), sum(available & months >= 4 * t))
  }
  fifth <- subset(full, measure == "diffusion" & t == 5)
  expect_equal(fifth$n, 20)
  expect_equal(round(fifth$estimate, 4), 0.0432)
  expect_equal(round(c(fifth$p_hc1, fifth$p_hc3), 3), c(0.029, 0.126))
})

test_that("the last panel rate differs from non-leader take-up", {
  q <- tibble::deframe(read_result("quantities.csv"))
  expect_equal(round(unname(q["mean_absolute_gap_pp"]), 3), 1.218)
})

test_that("the two horizon changes displace different top leaders", {
  ranks <- subset(read_result("scaled_t.csv"), t_scale %in% c(0.75, 1.25))
  expect_equal(table(factor(ranks$village, levels = villages)) |> as.integer(), rep(2L, length(villages)))
  expect_true(all(ranks$n_top == 1))
  changed <- subset(ranks, original_top_score < top_score)
  changed <- changed[order(changed$t_scale), ]
  expect_equal(changed$village, c(47, 55))
  expect_equal(changed$t_scale, c(0.75, 1.25))
  expect_equal(changed$horizon, c(4, 8))
  expect_equal(round(1 - changed$original_top_score / changed$top_score, 6), c(0.043520, 0.039935))
})

test_that("fixed-horizon errors match the common-horizon regressions", {
  pred <- read_result("prediction.csv")
  expect_equal(pred$rounds, horizons)
  for (name in c("Communication", "Diffusion")) {
    label <- paste(name, "+ exposure")
    rmse <- cross_section$loo_rmse[cross_section$label == label]
    expect_equal(pred[[tolower(name)]][pred$rounds == common_t], rmse)
  }
})

test_that("additional introductions and transmission rounds cannot reduce reach", {
  x <- read_result("outreach.csv")
  expect_equal(nrow(x), 43 * 7 * 5)
  expect_true(all(x$contacts <= x$informed & x$informed <= x$n))
  expect_true(all(x$enrolled <= x$informed & x$enrolled >= 0))
  for (key in c("informed", "enrolled")) {
    path <- xtabs(x[[key]] ~ village + method + rounds, data = x)
    expect_true(all(path[, , 2:5] >= path[, , 1:4]))
    ids <- paste0("random", c(5, 10, 11, 12))
    expect_true(all(path[, ids[2:4], ] >= path[, ids[1:3], ]))
  }
})
