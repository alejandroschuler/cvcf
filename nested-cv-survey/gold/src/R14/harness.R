suppressMessages(library(ranger))
env <- new.env()
source("plant/R/chunk_dr.R", local = env)
K <- 5; n <- 400
set.seed(1)
dat <- data.frame(x1 = rnorm(n), x2 = rnorm(n), x3 = runif(n), x4 = rbinom(n, 1, 0.5))
dat$a <- rbinom(n, 1, plogis(0.5 * dat$x1)); dat$y <- dat$x1 + dat$a * (1 + dat$x2) + rnorm(n)
dat <- dat[, c("y", "a", "x1", "x2", "x3", "x4")]
real_fit <- env$fit_nuisance
log <- character(0)
env$fit_nuisance <- function(kind, dat) { log <<- c(log, kind); real_fit(kind, dat) }
cd <- tempfile("nuis"); res <- env$dr_cate_chunks(dat, K = K, cache_dir = cd)
counts <- table(log); print(counts)
expected <- K * (K - 1) / 2
cat("expected per nuisance:", expected, " files on disk:", length(list.files(cd)), "\n")
stopifnot(all(counts == expected), length(counts) == 2, length(list.files(cd)) == 2 * expected, cor(res$tau, 1 + dat$x2) > 0.3)
log <- character(0)
res2 <- env$dr_cate_chunks(dat, K = K, cache_dir = cd)
stopifnot(length(log) == 0, all.equal(res$tau, res2$tau))
cat("PASS\n")
