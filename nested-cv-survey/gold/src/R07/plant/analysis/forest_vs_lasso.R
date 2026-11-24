library(ranger)
library(glmnet)

fit_forest <- function(dat, mtry) {
  ranger(y ~ ., data = dat, num.trees = 120, mtry = mtry, num.threads = 1)
}

fit_lasso <- function(dat, lambda = 0.05) {
  glmnet(as.matrix(dat[, -1]), dat$y, alpha = 1, lambda = lambda)
}

sq_loss <- function(fit, d) {
  if (inherits(fit, "ranger")) {
    p <- predict(fit, data = d)$predictions
  } else {
    p <- as.numeric(predict(fit, newx = as.matrix(d[, -1])))
  }
  mean((d$y - p)^2)
}

compare_forest_lasso <- function(dat, K = 5, mtry_grid = c(1, 3, 6), fit_fun = fit_forest, seed = 8) {
  n <- nrow(dat)
  set.seed(seed)
  fold <- sample(rep_len(1:K, n))

  pair_fit <- matrix(list(), K, K)
  for (a in 1:(K - 1)) {
    for (b in (a + 1):K) {
      tr <- dat[!(fold %in% c(a, b)), ]
      pair_fit[[a, b]] <- lapply(mtry_grid, function(m) fit_fun(tr, m))
    }
  }

  res <- data.frame(fold = 1:K, mtry = NA, forest = NA, lasso = NA)
  for (v in 1:K) {
    score <- sapply(seq_along(mtry_grid), function(s) {
      mean(sapply(setdiff(1:K, v), function(j) {
        sq_loss(pair_fit[[min(v, j), max(v, j)]][[s]], dat[fold == j, ])
      }))
    })
    best <- mtry_grid[which.min(score)]
    train <- dat[fold != v, ]
    test <- dat[fold == v, ]
    res$mtry[v] <- best
    res$forest[v] <- sq_loss(fit_fun(train, best), test)
    res$lasso[v] <- sq_loss(fit_lasso(train), test)
  }
  res
}

if (sys.nframe() == 0L) {
  set.seed(4)
  n <- 600
  X <- matrix(rnorm(n * 6), n, 6)
  colnames(X) <- paste0("w", 1:6)
  dat <- data.frame(y = X[, 1] + X[, 2]^2 + X[, 3] * X[, 4] + rnorm(n), X)
  res <- compare_forest_lasso(dat)
  print(res)
  print(colMeans(res[, c("forest", "lasso")]))
}
