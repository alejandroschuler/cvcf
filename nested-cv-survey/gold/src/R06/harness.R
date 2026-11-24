suppressMessages(library(glmnet))
env <- new.env()
source("plant/R/plr_groups.R", local = env)
K <- 5; L <- 3; n <- 400
set.seed(1)
x <- matrix(rnorm(n * 6), n, 6); a <- x[, 1] + rnorm(n); y <- as.numeric(a + x[, 2] + rnorm(n))
real_fit <- env$fit_outcome
log <- integer(0)
env$fit_outcome <- function(x, y, lambda) { log <<- c(log, nrow(x)); real_fit(x, y, lambda) }
res <- env$plr_crossfit(x, y, a, G = K)
observed <- sum(log == n * (K - 2) / K)
expected <- L * K * (K - 1) / 2
cat("outer fits:", sum(log == n * (K - 1) / K), " inner fits:", observed, " expected:", expected, "\n")
cat("theta", res$theta, "se", res$se, "\n")
stopifnot(observed == expected, is.finite(res$theta))
cat("PASS\n")
