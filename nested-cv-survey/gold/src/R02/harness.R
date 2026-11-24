suppressMessages(library(glmnet))
env <- new.env()
source("plant/R/block_selection.R", local = env)
K <- 5; n <- 400
set.seed(1)
x <- matrix(rnorm(n * 8), n, 8); y <- as.numeric(x[, 1] - x[, 2] + rnorm(n))
real_fit <- env$fit_path
log <- integer(0)
env$fit_path <- function(x, y, ...) { log <<- c(log, nrow(x)); real_fit(x, y, ...) }
res <- env$block_penalty_selection(x, y, K = K)
observed <- sum(log == n * (K - 2) / K)
expected <- K * (K - 1) / 2
cat("outer fits:", sum(log == n * (K - 1) / K), " inner glmnet calls:", observed, " expected:", expected, "\n")
print(res)
stopifnot(observed == expected, all(is.finite(res$test_mse)))
cat("PASS\n")
