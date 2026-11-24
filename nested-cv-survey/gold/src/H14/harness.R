suppressMessages({library(glmnet); library(ranger); library(nnls)})
load_defs <- function(file) {
  for (e in parse(file)) {
    if ((is.call(e) && identical(e[[1]], as.name("library"))) ||
        (is.call(e) && identical(e[[1]], as.name("<-")) && is.call(e[[3]]) && identical(e[[3]][[1]], as.name("function"))))
      eval(e, globalenv())
  }
}
load_defs("plant/analysis/short_stacking_dml.R")
set.seed(18)
n <- 600; K <- 5
x <- matrix(rnorm(n * 6), n, 6); colnames(x) <- paste0("x", 1:6)
a <- rbinom(n, 1, plogis(x[, 1]))
y <- 0.7 * a + x[, 1] + x[, 2]^2 + rnorm(n)
fold_id <- sample(rep(1:K, length.out = n))
res <- short_stack_plm(x, a, y, fold_id)
cat("theta:", round(res$theta, 3), "\nweights:", round(res$weights, 3), "\n")
stopifnot(is.finite(res$theta), abs(sum(res$weights) - 1) < 1e-8)
cat("ran without error\nPASS\n")
