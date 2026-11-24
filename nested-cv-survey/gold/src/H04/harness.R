suppressMessages({library(ranger); library(memoise)})
load_defs <- function(file) {
  for (e in parse(file)) {
    if ((is.call(e) && identical(e[[1]], as.name("library"))) ||
        (is.call(e) && identical(e[[1]], as.name("<-")) && is.call(e[[3]]) && identical(e[[3]][[1]], as.name("function"))))
      eval(e, globalenv())
  }
}
load_defs("plant/analysis/plm_forest_memo.R")
cnt <- new.env(); cnt$sizes <- integer(0)
# count executions of the fitting code (inside the memoised function), not wrapper calls
counted_fit <- function(x_tr, y_tr, mtry) {
  cnt$sizes <- c(cnt$sizes, nrow(x_tr))
  forest_fit(x_tr, y_tr, mtry)
}
set.seed(14)
n <- 500; B <- 5; L <- 3
x <- matrix(rnorm(n * 8), n, 8); colnames(x) <- paste0("w", 1:8)
a <- rbinom(n, 1, plogis(x[, 1]))
y <- 0.5 * a + x[, 1] + x[, 2]^2 + rnorm(n)
block_id <- sample(rep(1:B, length.out = n))
res <- plm_forest(x, a, y, block_id, fit_fun = counted_fit)
cat("theta:", round(res$theta, 3), "\n")
n_train <- n * (B - 1) / B
inner <- sum(cnt$sizes < n_train); final <- sum(cnt$sizes == n_train)
cat("inner fits:", inner, " final refits:", final, "\n")
expected <- L * B * (B - 1)
cat("expected:", expected, "observed:", inner, "\n")
stopifnot(inner == expected, final == B)
cat("PASS\n")
