suppressMessages(library(glmnet))
load_defs <- function(file) {
  for (e in parse(file)) {
    if ((is.call(e) && identical(e[[1]], as.name("library"))) ||
        (is.call(e) && identical(e[[1]], as.name("<-")) && is.call(e[[3]]) && identical(e[[3]][[1]], as.name("function"))))
      eval(e, globalenv())
  }
}
load_defs("plant/analysis/dml_lasso_effect.R")
set.seed(16)
n <- 500; p <- 30; K <- 5
x <- matrix(rnorm(n * p), n, p)
a <- x[, 1] + rnorm(n)
y <- 0.5 * a + x[, 1] + x[, 2] + rnorm(n)
fold_id <- sample(rep(1:K, length.out = n))
res <- dml_lasso(x, a, y, fold_id)
print(round(res, 3))
stopifnot(all(is.finite(res)))
cat("ran without error\nPASS\n")
