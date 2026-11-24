# usage: Rscript harness.R  (run from gold/src/A07)
suppressMessages(library(glmnet))
load_defs <- function(file) {
  for (e in parse(file)) {
    if ((is.call(e) && identical(e[[1]], as.name("library"))) ||
        (is.call(e) && identical(e[[1]], as.name("<-")) && is.call(e[[3]]) && identical(e[[3]][[1]], as.name("function"))))
      eval(e, globalenv())
  }
}
load_defs("plant/analysis/trial_adjusted_ate.R")
cnt <- new.env(); cnt$glmnet <- 0; cnt$cvglmnet <- 0; cnt$foldsizes <- integer(0)
trace("glmnet", quote(.GlobalEnv$cnt$glmnet <- .GlobalEnv$cnt$glmnet + 1), print = FALSE, where = asNamespace("glmnet"))
cv.glmnet <- function(x, y, ..., foldid) {
  cnt$cvglmnet <- cnt$cvglmnet + 1
  cnt$foldsizes <- c(cnt$foldsizes, table(foldid))
  glmnet::cv.glmnet(x, y, ..., foldid = foldid)
}
set.seed(1)
n <- 500; p <- 20; K <- 5
x <- matrix(rnorm(n * p), n, p); a <- rbinom(n, 1, 0.5)
y <- 1 + x[, 1] + 0.5 * x[, 2] * a + a + rnorm(n)
fold_id <- sample(rep(1:K, length.out = n))
res <- crossfit_ate(x, y, a, fold_id)
total_glmnet <- cnt$glmnet
# each cv.glmnet call makes one full-path fit plus (K-1) fold fits
fold_fits <- total_glmnet - cnt$cvglmnet
cat("cv.glmnet calls:", cnt$cvglmnet, "\nglmnet() calls:", total_glmnet, "\nfold fits:", fold_fits,
    "\nfoldid sizes (outer-fold units):", unique(cnt$foldsizes), "\nATE:", round(res$estimate, 3), "\n")
expected <- K * (K - 1)
cat("expected:", expected, "observed:", fold_fits, "\n")
stopifnot(fold_fits == expected, cnt$cvglmnet == K, all(cnt$foldsizes == n / K))
cat("PASS\n")
