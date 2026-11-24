suppressMessages({library(mlr3); library(mlr3learners); library(mlr3tuning); library(paradox)})
load_defs <- function(file) {
  for (e in parse(file)) {
    if ((is.call(e) && identical(e[[1]], as.name("library"))) ||
        (is.call(e) && identical(e[[1]], as.name("<-")) && is.call(e[[3]]) && identical(e[[3]][[1]], as.name("function"))))
      eval(e, globalenv())
  }
}
load_defs("plant/analysis/mlr3_tuned_rf_error.R")
lgr::get_logger("mlr3")$set_threshold("warn"); lgr::get_logger("bbotk")$set_threshold("warn")
cnt <- new.env(); cnt$sizes <- integer(0)
LearnerCounted <- R6::R6Class("LearnerCounted", inherit = mlr3learners::LearnerRegrRanger,
  private = list(.train = function(task) {
    cnt$sizes <- c(cnt$sizes, task$nrow)
    super$.train(task)
  }))
counted <- LearnerCounted$new(); counted$param_set$values$num.trees <- 100
set.seed(4)
n <- 500; K <- 5; L <- 3
dat <- as.data.frame(matrix(rnorm(n * 8), n, 8)); names(dat) <- paste0("v", 1:8)
dat$y <- dat$v1 + dat$v2^2 + rnorm(n)
fold_id <- sample(rep(1:K, length.out = n))
res <- tuned_rf_test_error(dat, "y", fold_id, learner = counted)
print(res)
inner <- sum(cnt$sizes < n * (K - 1) / K); final <- sum(cnt$sizes == n * (K - 1) / K)
cat("inner fits:", inner, " final refits:", final, "\n")
expected <- L * K * (K - 1)
cat("expected:", expected, "observed:", inner, "\n")
stopifnot(inner == expected, final == K)
cat("PASS\n")
