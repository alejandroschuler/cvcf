suppressMessages({library(memoise); library(purrr)})
env <- new.env()
source("plant/analysis/poly_memo.R", local = env)
K <- 5; L <- 3; n <- 400
set.seed(1)
dat <- data.frame(x1 = rnorm(n), x2 = runif(n, -1, 1), x3 = rbinom(n, 1, 0.4))
dat$y <- with(dat, x1^2 + x2 + rnorm(n))
real_fit <- env$fit_poly
log <- integer(0)
env$fit_poly <- function(dat, degree) { log <<- c(log, nrow(dat)); real_fit(dat, degree) }
res <- env$memo_poly_error(dat, K = K)
observed <- sum(log == n * (K - 2) / K)
expected <- L * K * (K - 1) / 2
cat("outer fits:", sum(log == n * (K - 1) / K), " inner fits:", observed, " expected:", expected, "\n")
print(res)
stopifnot(observed == expected, all(is.finite(res$mse)))
cat("PASS\n")
