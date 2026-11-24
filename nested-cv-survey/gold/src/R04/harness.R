suppressMessages({library(glmnet); library(ranger)})
env <- new.env()
source("plant/analysis/stacked_error.R", local = env)
K <- 5; M <- 3; n <- 400
set.seed(1)
x <- matrix(rnorm(n * 6), n, 6); y <- as.numeric(x[, 1] + x[, 2] * x[, 3] + rnorm(n))
real_fit <- env$fit_base
log <- integer(0)
env$fit_base <- function(m, x, y) { log <<- c(log, nrow(x)); real_fit(m, x, y) }
res <- env$stack_test_error(x, y, K = K)
observed <- sum(log == n * (K - 2) / K)
expected <- M * K * (K - 1) / 2
cat("outer fits:", sum(log == n * (K - 1) / K), " inner fits:", observed, " expected:", expected, "\n")
print(round(colMeans(res), 3))
stopifnot(observed == expected, all(is.finite(res)))
cat("PASS\n")
