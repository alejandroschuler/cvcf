suppressMessages(library(xgboost))
env <- new.env()
source("plant/analysis/paired_boosting.R", local = env)
K <- 6; n <- 600
set.seed(1)
x <- matrix(rnorm(n * 6), n, 6); y <- as.numeric(x[, 1] + x[, 2]^2 + rnorm(n))
real_fit <- env$train_booster
log <- integer(0)
env$train_booster <- function(dtrain, evals, nrounds) { log <<- c(log, nrow(dtrain)); real_fit(dtrain, evals, nrounds) }
res <- env$paired_boost_error(x, y, K = K, nrounds = 100)
print(res)
observed <- length(log); expected <- K / 2
cat("training sizes:", log, " inner fits:", observed, " expected:", expected, "\n")
stopifnot(observed == expected, all(log == n * (K - 2) / K), all(is.finite(res$mse)), all(res$best_round >= 1))
cat("PASS\n")
