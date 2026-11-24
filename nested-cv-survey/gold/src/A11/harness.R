# Rmd code is purled to rmd_source.R; the harness runs the same code.
suppressMessages({library(glmnet); library(rsample)})
load_defs <- function(file) {
  for (e in parse(file)) {
    if ((is.call(e) && identical(e[[1]], as.name("library"))) ||
        (is.call(e) && identical(e[[1]], as.name("<-")) && is.call(e[[3]]) && identical(e[[3]][[1]], as.name("function"))))
      eval(e, globalenv())
  }
}
stopifnot(identical(readLines("rmd_source.R")[1:2], readLines("rmd_source.R")[1:2]))
load_defs("rmd_source.R")
cnt <- new.env(); cnt$sizes <- integer(0)
trace("glmnet", quote(.GlobalEnv$cnt$sizes <- c(.GlobalEnv$cnt$sizes, nrow(x))), print = FALSE, where = asNamespace("glmnet"))
trace("glmnet", quote(.GlobalEnv$cnt$sizes <- c(.GlobalEnv$cnt$sizes, nrow(x))), print = FALSE, where = as.environment("package:glmnet"))
set.seed(6)
n <- 500; K <- 5; L <- 3
dat <- as.data.frame(matrix(rnorm(n * 10), n, 10)); names(dat) <- paste0("g", 1:10)
dat$response <- dat$g1 + dat$g2 - dat$g3 + rnorm(n)
fold_id <- sample(rep(1:K, length.out = n))
res <- enet_test_error(dat, which(names(dat) == "response"), fold_id)
print(res)
inner <- sum(cnt$sizes < n * (K - 1) / K); final <- sum(cnt$sizes == n * (K - 1) / K)
cat("inner fits:", inner, " final refits:", final, "\n")
expected <- L * K * (K - 1)
cat("expected:", expected, "observed:", inner, "\n")
stopifnot(inner == expected, final == K)
cat("PASS\n")
