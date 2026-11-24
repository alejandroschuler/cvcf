suppressMessages(library(xgboost))
load_defs <- function(file) {
  for (e in parse(file)) {
    if ((is.call(e) && identical(e[[1]], as.name("library"))) ||
        (is.call(e) && identical(e[[1]], as.name("<-")) && is.call(e[[3]]) && identical(e[[3]][[1]], as.name("function"))))
      eval(e, globalenv())
  }
}
load_defs("plant/analysis/readmission_boosting.R")
cnt <- new.env(); cnt$n <- 0; cnt$es <- 0
xgb.train_orig <- xgboost::xgb.train
xgb.train <- function(...) {
  a <- list(...)
  cnt$n <- cnt$n + 1
  if (!is.null(a$early_stopping_rounds) && !is.null(a$evals)) cnt$es <- cnt$es + 1
  xgb.train_orig(...)
}
set.seed(9)
n <- 800; K <- 5
df <- as.data.frame(matrix(rnorm(n * 6), n, 6)); names(df) <- paste0("z", 1:6)
df$out <- rbinom(n, 1, plogis(df$z1 - 0.5 * df$z2))
fold_id <- sample(rep(1:K, length.out = n))
res <- boosted_auc(df, "out", fold_id)
cat("mean AUC:", round(res$mean_auc, 3), " rounds:", res$rounds, "\n")
cat("expected:", K, "observed:", cnt$es, "\n")
stopifnot(cnt$es == K, cnt$n == K, res$mean_auc > 0.5)
cat("PASS\n")
