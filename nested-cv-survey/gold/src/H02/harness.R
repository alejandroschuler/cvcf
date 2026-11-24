suppressMessages(library(glmnet))
load_defs <- function(file) {
  for (e in parse(file)) {
    if ((is.call(e) && identical(e[[1]], as.name("library"))) ||
        (is.call(e) && identical(e[[1]], as.name("<-")) && is.call(e[[3]]) && identical(e[[3]][[1]], as.name("function"))))
      eval(e, globalenv())
  }
}
load_defs("plant/analysis/aipw_ridge_cache.R")
cnt <- new.env(); cnt$sizes <- integer(0)
counted_fit <- function(x, y, lambda) {
  cnt$sizes <- c(cnt$sizes, nrow(x))
  ridge_fit(x, y, lambda)
}
set.seed(12)
n <- 500; K <- 5; L <- 3
x <- matrix(rnorm(n * 6), n, 6); colnames(x) <- paste0("cov", 1:6)
a <- rbinom(n, 1, plogis(x[, 1]))
y <- x[, 1] + a + rnorm(n)
fold_id <- sample(rep(1:K, length.out = n))
res <- crossfit_aipw_ridge(x, a, y, fold_id, lambdas = c(0.01, 0.1, 1), fit_fun = counted_fit)
cat("ATE:", round(res$estimate, 3), "\n")
inner <- sum(cnt$sizes < n * (K - 1) / K); final <- sum(cnt$sizes == n * (K - 1) / K)
cat("inner fits:", inner, " final refits:", final, "\n")
expected <- L * K * (K - 1)
cat("expected:", expected, "observed:", inner, "\n")
stopifnot(inner == expected, final == K)
cat("PASS\n")
