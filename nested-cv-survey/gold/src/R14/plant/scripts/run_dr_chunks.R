source("R/chunk_dr.R")

set.seed(77)
n <- 900
dat <- data.frame(x1 = rnorm(n), x2 = rnorm(n), x3 = runif(n), x4 = rbinom(n, 1, 0.5))
dat$a <- rbinom(n, 1, plogis(0.6 * dat$x1 - 0.4 * dat$x4))
tau <- 1 + dat$x2
dat$y <- 0.5 * dat$x1 + dat$x3 + dat$a * tau + rnorm(n)
dat <- dat[, c("y", "a", "x1", "x2", "x3", "x4")]

fit <- dr_cate_chunks(dat, K = 5, cache_dir = "output/nuisance_cache")
cat("average effect:", round(fit$ate, 3), " truth:", round(mean(tau), 3), "\n")
cat("correlation with true effect:", round(cor(fit$tau, tau), 3), "\n")
