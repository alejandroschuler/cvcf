library(targets)

tar_option_set(packages = "glmnet")
tar_source("R")

K <- 5
lambdas <- c(0.3, 0.1, 0.03)

list(
  tar_target(cohort, simulate_cohort(n = 600, p = 15, seed = 5)),
  tar_target(fold_id, assign_folds(nrow(cohort$x), K, seed = 21)),
  tar_target(pair_grid, make_pair_grid(K, lambdas)),
  tar_target(pair_fit, fit_pair(cohort, fold_id, pair_grid), pattern = map(pair_grid)),
  tar_target(inner_err, assemble_inner(pair_fit, K, lambdas)),
  tar_target(outer_fold, seq_len(K)),
  tar_target(outer_res, run_outer(cohort, fold_id, inner_err, lambdas, outer_fold),
             pattern = map(outer_fold)),
  tar_target(error_report, report_error(outer_res))
)
