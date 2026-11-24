suppressMessages({library(glmnet); library(memoise)})
env <- new.env()
source("plant/analysis/enet_mix_tuning.R", local = env)
K <- 5; L <- 3; n <- 400
set.seed(1)
X <- matrix(rnorm(n * 6), n, 6); colnames(X) <- paste0("g", 1:6)
dat <- data.frame(y = X[, 1] + rnorm(n), X)
real_fit <- env$fit_enet
log <- integer(0)
env$fit_enet <- function(dat, alpha) { log <<- c(log, nrow(dat)); real_fit(dat, alpha) }
res <- env$tuned_enet_error(dat, K = K)
observed <- sum(log == n * (K - 2) / K)
expected <- L * K * (K - 1) / 2
cat("outer fits:", sum(log == n * (K - 1) / K), " inner fits executed:", observed, " expected:", expected, "\n")
print(res)
stopifnot(observed == expected, all(is.finite(res$mse)))
cat("PASS\n")
