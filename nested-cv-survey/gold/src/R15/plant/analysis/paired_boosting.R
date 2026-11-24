# Test error of gradient boosting with the number of rounds chosen on a held-out partner.
# The six folds are paired as (1,2), (3,4), (5,6). For outer fold v, the partner fold u
# is the inner validation set: the booster is trained on the four folds that are neither
# v nor u, and the number of rounds is the one that minimises the loss on u.
# The booster for the pair {v, u} is trained once, to a fixed number of rounds, with both
# folds in the evaluation set. Outer fold v reads the loss curve of u and outer fold u
# reads the curve of v, so one boosting path serves both. Neither fold is used to stop
# the path, so the curve of u is untouched by v and the other way round.
library(xgboost)

train_booster <- function(dtrain, evals, nrounds) {
  xgb.train(
    params = list(objective = "reg:squarederror", max_depth = 3, learning_rate = 0.1,
                  subsample = 0.8, nthread = 1, seed = 1),
    data = dtrain, nrounds = nrounds, evals = evals, verbose = 0
  )
}

paired_boost_error <- function(x, y, K = 6, nrounds = 200, fit_fun = train_booster, seed = 61) {
  stopifnot(K %% 2 == 0)
  n <- nrow(x)
  set.seed(seed)
  fold <- sample(rep_len(seq_len(K), n))
  partner <- function(v) if (v %% 2 == 1) v + 1L else v - 1L
  mat <- function(k) xgb.DMatrix(x[fold == k, , drop = FALSE], label = y[fold == k])

  cache <- new.env()
  out <- data.frame(fold = seq_len(K), partner = NA_integer_, best_round = NA_integer_, mse = NA_real_)
  for (v in seq_len(K)) {
    u <- partner(v)
    key <- paste(sort(c(v, u)), collapse = "_")
    if (is.null(cache[[key]])) {
      train <- !(fold %in% c(v, u))
      ev <- list(mat(v), mat(u))
      names(ev) <- paste0("f", c(v, u))
      cache[[key]] <- fit_fun(xgb.DMatrix(x[train, , drop = FALSE], label = y[train]), ev, nrounds)
    }
    bst <- cache[[key]]
    curve <- attributes(bst)$evaluation_log[[paste0("f", u, "_rmse")]]
    best <- which.min(curve)
    pred <- predict(bst, x[fold == v, , drop = FALSE], iterationrange = c(1, best))
    out$partner[v] <- u
    out$best_round[v] <- best
    out$mse[v] <- mean((y[fold == v] - pred)^2)
  }
  out
}

if (sys.nframe() == 0L) {
  set.seed(19)
  n <- 900
  x <- matrix(rnorm(n * 8), n, 8)
  y <- as.numeric(sin(x[, 1]) + x[, 2] * x[, 3] + 0.5 * x[, 4]^2 + rnorm(n, sd = 0.5))
  res <- paired_boost_error(x, y)
  print(res)
  cat("mean test mse:", round(mean(res$mse), 3), "\n")
}
