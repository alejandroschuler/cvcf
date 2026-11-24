suppressMessages(library(mgcv))
load_defs <- function(file) {
  for (e in parse(file)) {
    if ((is.call(e) && identical(e[[1]], as.name("library"))) ||
        (is.call(e) && identical(e[[1]], as.name("<-")) && is.call(e[[3]]) && identical(e[[3]][[1]], as.name("function"))))
      eval(e, globalenv())
  }
}
load_defs("plant/analysis/gam_crossfit_ate.R")
set.seed(17)
n <- 800; K <- 5
dat <- data.frame(age = runif(n, 30, 80), bmi = rnorm(n, 27, 4), sbp = rnorm(n, 130, 15))
dat$trt <- rbinom(n, 1, plogis((dat$age - 55) / 20))
dat$y <- sin(dat$age / 10) + 0.05 * dat$bmi + 0.5 * dat$trt + rnorm(n, sd = 0.5)
fold_id <- sample(rep(1:K, length.out = n))
for (sm in c("GCV.Cp", "REML")) {
  res <- crossfit_gam_ate(dat, fold_id, smoother = sm)
  cat(sm, ":", round(res, 3), "\n")
  stopifnot(all(is.finite(res)))
}
cat("ran without error\nPASS\n")
