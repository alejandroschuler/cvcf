suppressMessages({library(memoise); library(mgcv); library(xgboost)})
env <- new.env()
source("plant/analysis/stacked_aipw.R", local = env)
K <- 5; M <- 3; n <- 400
set.seed(1)
dat <- data.frame(x1 = rnorm(n), x2 = rnorm(n), x3 = rbinom(n, 1, 0.5))
dat$a <- rbinom(n, 1, plogis(0.5 * dat$x1)); dat$y <- with(dat, a + x1 + x2^2 + rnorm(n))
dat <- dat[, c("y", "a", "x1", "x2", "x3")]
real_fit <- env$fit_base
log <- integer(0)
env$fit_base <- function(m, dat) { log <<- c(log, nrow(dat)); real_fit(m, dat) }
res <- env$stacked_aipw(dat, K = K)
observed <- sum(log == n * (K - 2) / K)
expected <- M * K * (K - 1) / 2
cat("outer fits:", sum(log == n * (K - 1) / K), " inner fits:", observed, " expected:", expected, "\n")
print(res)
stopifnot(observed == expected, is.finite(res[["ate"]]))
cat("PASS\n")
