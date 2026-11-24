suppressMessages(library(glmnet))
env <- new.env()
source("plant/analysis/lasso_error_se.R", local = env)
K <- 5; L <- 1; n <- 400
set.seed(1)
x <- matrix(rnorm(n * 8), n, 8); y <- as.numeric(x[, 1] - x[, 2] + rnorm(n))
real_fit <- env$fit_learner
log <- integer(0)
env$fit_learner <- function(x, y, ...) { log <<- c(log, nrow(x)); real_fit(x, y, ...) }
res <- env$nested_error_se(x, y, K = K, lambda = 0.05, fit_fun = env$fit_learner)
inner_size <- n * (K - 2) / K
observed <- sum(log == inner_size)
expected <- K * (K - 1) / 2 * L
cat("outer fits:", sum(log == n * (K - 1) / K), " inner fits:", observed, " expected:", expected, "\n")
cat("cv_err", res$cv_err, "se_nested", res$se_nested, "\n")
stopifnot(observed == expected, all(is.finite(res$inner_est)))
cat("PASS\n")
