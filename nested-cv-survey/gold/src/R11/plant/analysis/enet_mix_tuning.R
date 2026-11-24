library(glmnet)
library(memoise)

fit_enet <- function(dat, alpha) {
  glmnet(as.matrix(dat[, -1]), dat$y, alpha = alpha, lambda = 0.08)
}

enet_mse <- function(fit, dat) {
  mean((dat$y - as.numeric(predict(fit, newx = as.matrix(dat[, -1]))))^2)
}

tuned_enet_error <- function(dat, K = 5, alphas = c(0, 0.5, 1), fit_fun = fit_enet, seed = 12) {
  n <- nrow(dat)
  set.seed(seed)
  fold <- sample(rep_len(1:K, n))

  fit_memo <- memoise(function(train, alpha) fit_fun(train, alpha))

  out <- data.frame(fold = 1:K, alpha = NA, mse = NA)
  for (v in 1:K) {
    score <- numeric(length(alphas))
    for (s in seq_along(alphas)) {
      loss <- numeric(0)
      for (j in setdiff(1:K, v)) {
        keep <- !(fold == v | fold == j)
        fit <- fit_memo(dat[keep, ], alphas[s])
        loss <- c(loss, enet_mse(fit, dat[fold == j, ]))
      }
      score[s] <- mean(loss)
    }
    best <- alphas[which.min(score)]
    fit <- fit_fun(dat[fold != v, ], best)
    out$alpha[v] <- best
    out$mse[v] <- enet_mse(fit, dat[fold == v, ])
  }
  out
}

if (sys.nframe() == 0L) {
  set.seed(15)
  n <- 500
  p <- 15
  X <- matrix(rnorm(n * p), n, p)
  X[, 2] <- X[, 1] + rnorm(n, sd = 0.3)
  colnames(X) <- paste0("g", 1:p)
  dat <- data.frame(y = X[, 1] + X[, 2] - X[, 5] + rnorm(n), X)
  res <- tuned_enet_error(dat)
  print(res)
}
