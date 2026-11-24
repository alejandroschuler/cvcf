suppressMessages(library(ranger))
env <- new.env()
source("plant/analysis/aipw_forest.R", local = env)
K <- 5; L <- 3; n <- 400
set.seed(1)
dat <- data.frame(matrix(rnorm(n * 5), n, 5)); names(dat) <- paste0("x", 1:5)
dat$a <- rbinom(n, 1, plogis(0.5 * dat$x1)); dat$y <- dat$a + dat$x1 + rnorm(n)
dat <- dat[, c("y", "a", paste0("x", 1:5))]
real_fit <- env$fit_forest
log <- integer(0)
env$fit_forest <- function(dat, ...) { log <<- c(log, nrow(dat)); real_fit(dat, ...) }
res <- env$crossfit_aipw(dat, K = K)
observed <- sum(log == n * (K - 2) / K)
expected <- L * K * (K - 1) / 2
cat("outer fits:", sum(log == n * (K - 1) / K), " inner fits:", observed, " expected:", expected, "\n")
cat("ate", res$ate, "se", res$se, "\n")
stopifnot(observed == expected, is.finite(res$ate))
cat("PASS\n")
