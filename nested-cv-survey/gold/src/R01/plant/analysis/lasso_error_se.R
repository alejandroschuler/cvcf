# Standard error of a K-fold error estimate for a lasso fit
library(glmnet)

fit_learner <- function(x, y, lambda) {
  glmnet(x, y, family = "gaussian", alpha = 1, lambda = lambda)
}

predict_learner <- function(fit, x) {
  as.numeric(predict(fit, newx = x))
}

nested_error_se <- function(x, y, K = 5, lambda = 0.05, fit_fun = fit_learner, seed = 2024) {
  n <- nrow(x)
  set.seed(seed)
  fold <- sample(rep_len(seq_len(K), n))
  rows <- split(seq_len(n), fold)

  outer_loss <- rep(NA_real_, n)
  for (v in seq_len(K)) {
    train <- which(fold != v)
    fit <- fit_fun(x[train, , drop = FALSE], y[train], lambda)
    pred <- predict_learner(fit, x[rows[[v]], , drop = FALSE])
    outer_loss[rows[[v]]] <- (y[rows[[v]]] - pred)^2
  }

  inner_loss <- matrix(NA_real_, K, K)
  for (v in 1:(K - 1)) {
    for (j in (v + 1):K) {
      train <- which(fold != v & fold != j)
      fit <- fit_fun(x[train, , drop = FALSE], y[train], lambda)
      pv <- predict_learner(fit, x[rows[[v]], , drop = FALSE])
      pj <- predict_learner(fit, x[rows[[j]], , drop = FALSE])
      inner_loss[v, j] <- mean((y[rows[[j]]] - pj)^2)
      inner_loss[j, v] <- mean((y[rows[[v]]] - pv)^2)
    }
  }
  inner_est <- rowSums(inner_loss, na.rm = TRUE) / (K - 1)

  cv_err <- mean(outer_loss)
  gap <- outer_loss - inner_est[fold]
  mse_hat <- mean(gap^2)
  naive_se <- sd(outer_loss) / sqrt(n)
  list(cv_err = cv_err, inner_est = inner_est, mse_hat = mse_hat,
       se_nested = sqrt(mse_hat / n),se_naive = naive_se)
}

if (sys.nframe() == 0L) {
  set.seed(11)
  n <- 600
  p <- 20
  x <- matrix(rnorm(n * p), n, p)
  beta <- c(1.5, -1, 0.8, rep(0, p - 3))
  y <- as.numeric(x %*% beta + rnorm(n))
  res <- nested_error_se(x, y, K = 5, lambda = 0.05)
  cat(sprintf("error %.3f, nested se %.3f, naive se %.3f\n",
              res$cv_err, res$se_nested, res$se_naive))
}
