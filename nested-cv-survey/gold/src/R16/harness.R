suppressMessages(library(mgcv))
env <- new.env()
source("plant/analysis/fano_tuning.R", local = env)
K <- 7; L <- 3; n <- 420
set.seed(1)
dat <- data.frame(x1 = runif(n, -3, 3), x2 = rnorm(n), x3 = rbinom(n, 1, 0.5))
dat$y <- with(dat, sin(x1) + x2 + rnorm(n))
real_fit <- env$fit_gam
log <- integer(0)
env$fit_gam <- function(dat, k) { log <<- c(log, nrow(dat)); real_fit(dat, k) }
res <- env$fano_tuned_error(dat)
observed <- sum(log == n * 4 / K)
expected <- 7 * L
cat("outer fits:", sum(log == n * 6 / K), " inner fits:", observed, " expected:", expected, " (naive 21*L =", 21 * L, ")\n")
print(res)
stopifnot(observed == expected, all(is.finite(res$mse)))
# each point of the plane lies on 3 lines, each line has 3 points, any two points share one line
pts <- table(unlist(env$fano_lines)); stopifnot(all(pts == 3), length(pts) == 7)
for (a in 1:6) for (b in (a + 1):7) stopifnot(sum(sapply(env$fano_lines, function(l) all(c(a, b) %in% l))) == 1)
cat("PASS\n")
