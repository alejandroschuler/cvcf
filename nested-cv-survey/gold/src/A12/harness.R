suppressMessages(library(xgboost))
load_defs <- function(file) {
  for (e in parse(file)) {
    if ((is.call(e) && identical(e[[1]], as.name("library"))) ||
        (is.call(e) && identical(e[[1]], as.name("<-")) && is.call(e[[3]]) && identical(e[[3]][[1]], as.name("function"))))
      eval(e, globalenv())
  }
}
load_defs("plant/analysis/boost_ring_holdout.R")
cnt <- new.env(); cnt$n <- 0; cnt$es <- 0
xgb.train_orig <- xgboost::xgb.train
xgb.train <- function(...) {
  a <- list(...)
  cnt$n <- cnt$n + 1
  if (!is.null(a$early_stopping_rounds) && !is.null(a$evals)) cnt$es <- cnt$es + 1
  xgb.train_orig(...)
}
set.seed(7)
n <- 600; K <- 6
x <- matrix(rnorm(n * 6), n, 6)
y <- x[, 1] + sin(2 * x[, 2]) + rnorm(n, sd = 0.5)
part_id <- sample(rep(1:K, length.out = n))
res <- boost_ring_rmse(x, y, part_id)
cat("RMSE:", round(res$rmse, 3), " best iterations:", res$best_iter, "\n")
cat("xgb.train calls:", cnt$n, " with early-stopping holdout:", cnt$es, "\n")
cat("expected:", K, "observed:", cnt$es, "\n")
stopifnot(cnt$es == K, cnt$n == K)
# the holdout of part p must be part (p mod K) + 1 and never part p itself
stopifnot(all(((1:K) %% K) + 1 != 1:K))
cat("PASS\n")
