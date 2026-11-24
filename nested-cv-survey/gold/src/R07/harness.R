suppressMessages({library(ranger); library(glmnet)})
env <- new.env()
source("plant/analysis/forest_vs_lasso.R", local = env)
K <- 5; L <- 3; n <- 400
set.seed(1)
X <- matrix(rnorm(n * 6), n, 6); colnames(X) <- paste0("w", 1:6)
dat <- data.frame(y = X[, 1] + X[, 2]^2 + rnorm(n), X)
real_fit <- env$fit_forest
log <- integer(0)
env$fit_forest <- function(dat, mtry) { log <<- c(log, nrow(dat)); real_fit(dat, mtry) }
res <- env$compare_forest_lasso(dat, K = K)
observed <- sum(log == n * (K - 2) / K)
expected <- L * K * (K - 1) / 2
cat("outer fits:", sum(log == n * (K - 1) / K), " inner fits:", observed, " expected:", expected, "\n")
print(res)
stopifnot(observed == expected, all(is.finite(res$forest)))
cat("PASS\n")
