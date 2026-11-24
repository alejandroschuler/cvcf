fit_learner <- function(x, y, lambda) {
  glmnet(x, y, alpha = 1, lambda = lambda)
}

pred_learner <- function(fit, x) as.numeric(predict(fit, newx = x))

simulate_cohort <- function(n, p, seed) {
  set.seed(seed)
  x <- matrix(rnorm(n * p), n, p)
  y <- as.numeric(x[, 1:4] %*% c(1, -1, 0.7, 0.4) + rnorm(n))
  list(x = x, y = y)
}

assign_folds <- function(n, K, seed) {
  set.seed(seed)
  sample(rep_len(seq_len(K), n))
}

# one row per unordered pair of folds and per penalty
make_pair_grid <- function(K, lambdas) {
  pairs <- t(combn(K, 2))
  grid <- expand.grid(pair = seq_len(nrow(pairs)), lambda = lambdas)
  data.frame(a = pairs[grid$pair, 1], b = pairs[grid$pair, 2], lambda = grid$lambda)
}

fit_pair <- function(cohort, fold_id, row) {
  keep <- !(fold_id %in% c(row$a, row$b))
  fit <- fit_learner(cohort$x[keep, , drop = FALSE], cohort$y[keep], row$lambda)
  loss_on <- function(k) {
    i <- fold_id == k
    mean((cohort$y[i] - pred_learner(fit, cohort$x[i, , drop = FALSE]))^2)
  }
  data.frame(a = row$a, b = row$b, lambda = row$lambda, loss_a = loss_on(row$a), loss_b = loss_on(row$b))
}

# inner[v, j, l]: loss on fold j of the fit that leaves out folds v and j, penalty l
assemble_inner <- function(pair_fit, K, lambdas) {
  inner <- array(NA_real_, c(K, K, length(lambdas)))
  for (r in seq_len(nrow(pair_fit))) {
    l <- match(pair_fit$lambda[r], lambdas)
    a <- pair_fit$a[r]
    b <- pair_fit$b[r]
    inner[a, b, l] <- pair_fit$loss_a[r]
    inner[b, a, l] <- pair_fit$loss_b[r]
  }
  inner
}

run_outer <- function(cohort, fold_id, inner_err, lambdas, v) {
  K <- dim(inner_err)[1]
  inner_by_lambda <- apply(inner_err[v, -v, , drop = FALSE], 3, mean)
  best <- which.min(inner_by_lambda)
  keep <- fold_id != v
  fit <- fit_learner(cohort$x[keep, , drop = FALSE], cohort$y[keep], lambdas[best])
  i <- which(fold_id == v)
  data.frame(fold = v, row = i, lambda = lambdas[best],
             loss = (cohort$y[i] - pred_learner(fit, cohort$x[i, , drop = FALSE]))^2,
             inner = inner_by_lambda[best])
}

report_error <- function(outer_res) {
  gap <- outer_res$loss - outer_res$inner
  n <- nrow(outer_res)
  list(cv_error = mean(outer_res$loss),
       se_naive = sd(outer_res$loss) / sqrt(n),
       se_nested = sqrt(mean(gap^2) / n))
}
