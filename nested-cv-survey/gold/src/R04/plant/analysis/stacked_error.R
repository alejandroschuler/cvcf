# Test error of a stacked regression (lasso, ridge, forest) with data-driven weights.
# The rows are cut into K chunks. Chunk v is the outer test set. The stacking weights
# for chunk v come from predictions on the other chunks that no base fit has seen.
library(glmnet)
library(ranger)

learners <- c("lasso", "ridge", "forest")

fit_base <- function(m, x, y) {
  switch(m,
    lasso = glmnet(x, y, alpha = 1, lambda = 0.05),
    ridge = glmnet(x, y, alpha = 0, lambda = 0.3),
    forest = ranger(x = as.data.frame(x), y = y, num.trees = 100, min.node.size = 10, num.threads = 1)
  )
}

predict_base <- function(m, fit, x) {
  if (m == "forest") predict(fit, data = as.data.frame(x))$predictions else as.numeric(predict(fit, newx = x))
}

# Least squares weights restricted to the simplex (softmax parametrisation)
simplex_weights <- function(P, y) {
  M <- ncol(P)
  obj <- function(theta) {
    w <- exp(theta - max(theta)); w <- w / sum(w)
    sum((y - P %*% w)^2)
  }
  th <- optim(rep(0, M), obj, method = "BFGS")$par
  w <- exp(th - max(th))
  w / sum(w)
}

stack_test_error <- function(x, y, K = 5, fit_fun = fit_base, seed = 10) {
  n <- nrow(x)
  set.seed(seed)
  chunk <- sample(rep_len(seq_len(K), n))
  rows <- split(seq_len(n), chunk)
  pairs <- combn(K, 2)

  # One fit per base learner and pair of chunks {a, b}, trained on the K - 2 other chunks.
  # It predicts both held-out chunks, so it supplies inner predictions for outer chunk a
  # (on chunk b) and for outer chunk b (on chunk a).
  pair_pred <- vector("list", ncol(pairs))
  for (s in seq_len(ncol(pairs))) {
    a <- pairs[1, s]
    b <- pairs[2, s]
    keep <- !(chunk %in% c(a, b))
    pair_pred[[s]] <- lapply(learners, function(m) {
      fit <- fit_fun(m, x[keep, , drop = FALSE], y[keep])
      list(a = predict_base(m, fit, x[rows[[a]], , drop = FALSE]),
           b = predict_base(m, fit, x[rows[[b]], , drop = FALSE]))
    })
  }

  res <- matrix(NA_real_, K, length(learners) + 1,
                dimnames = list(NULL, c(learners, "stack")))
  for (v in seq_len(K)) {
    P <- NULL
    yy <- NULL
    for (j in setdiff(seq_len(K), v)) {
      s <- which(pairs[1, ] == min(v, j) & pairs[2, ] == max(v, j))
      side <- if (j == pairs[1, s]) "a" else "b"
      Pj <- sapply(seq_along(learners), function(m) pair_pred[[s]][[m]][[side]])
      P <- rbind(P, Pj)
      yy <- c(yy, y[rows[[j]]])
    }
    w <- simplex_weights(P, yy)

    keep <- chunk != v
    Pv <- sapply(learners, function(m) {
      predict_base(m, fit_fun(m, x[keep, , drop = FALSE], y[keep]), x[rows[[v]], , drop = FALSE])
    })
    res[v, ] <- c(colMeans((y[rows[[v]]] - Pv)^2), mean((y[rows[[v]]] - Pv %*% w)^2))
  }
  res
}

if (sys.nframe() == 0L) {
  set.seed(21)
  n <- 500
  x <- matrix(rnorm(n * 10), n, 10)
  y <- as.numeric(2 * x[, 1] + x[, 2] * x[, 3] + sin(2 * x[, 4]) + rnorm(n))
  res <- stack_test_error(x, y)
  print(round(colMeans(res), 3))
}
