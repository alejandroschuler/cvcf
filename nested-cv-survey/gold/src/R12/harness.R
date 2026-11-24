suppressMessages({library(glmnet); library(memoise)})
env <- new.env()
source("plant/R/block_riskdiff.R", local = env)
K <- 5; L <- 3; n <- 400
set.seed(1)
dat <- data.frame(x1 = rnorm(n), x2 = rnorm(n), x3 = rnorm(n), x4 = rbinom(n, 1, 0.3))
dat$a <- rbinom(n, 1, plogis(0.4 * dat$x1)); dat$y <- rbinom(n, 1, plogis(0.5 * dat$a + 0.5 * dat$x1))
real_fit <- env$fit_ridge_logit
log <- integer(0)
env$fit_ridge_logit <- function(dat, lambda) { log <<- c(log, nrow(dat)); real_fit(dat, lambda) }
res <- env$block_riskdiff(dat, K = K)
observed <- sum(log == n * (K - 2) / K)
expected <- L * K * (K - 1) / 2
cat("outer fits:", sum(log == n * (K - 1) / K), " inner fits executed:", observed, " expected:", expected, "\n")
cat("estimate", res$estimate, "se", res$se, "\n")
stopifnot(observed == expected, is.finite(res$estimate))
ln <- readLines("plant/analysis/risk_difference_blocks.Rmd"); out <- character(); inside <- FALSE
for (l in ln) { if (grepl("^```\\{r", l)) inside <- TRUE else if (inside && grepl("^```\\s*$", l)) inside <- FALSE else if (inside) out <- c(out, l) }
old <- setwd("plant/analysis"); invisible(capture.output(eval(parse(text = out), envir = new.env()))); setwd(old)
cat("PASS\n")
