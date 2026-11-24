suppressMessages(library(e1071))
load_defs <- function(file) {
  for (e in parse(file)) {
    if ((is.call(e) && identical(e[[1]], as.name("library"))) ||
        (is.call(e) && identical(e[[1]], as.name("<-")) && is.call(e[[3]]) && identical(e[[3]][[1]], as.name("function"))))
      eval(e, globalenv())
  }
}
load_defs("plant/analysis/svm_aipw_missing.R")
cnt <- new.env(); cnt$sizes <- integer(0); cnt$inner_sets <- list()
counted_fit <- function(x, y, cost) {
  cnt$sizes <- c(cnt$sizes, nrow(x))
  svm_fit(x, y, cost)
}
set.seed(15)
n <- 500; K <- 5; L <- 3
x <- matrix(rnorm(n * 4), n, 4); colnames(x) <- c("age", "tenure", "hours", "region_score")
resp <- rbinom(n, 1, plogis(0.8 + 0.5 * x[, 1]))
y <- ifelse(resp == 1, x[, 1] + x[, 2]^2 + rnorm(n), NA)
fold_id <- sample(rep(1:K, length.out = n))
res <- crossfit_mean_svm(x, y, resp, fold_id, fit_fun = counted_fit)
print(round(res, 3))
# responders in each outer training set vary, so count calls that are not final refits:
# a final refit uses all responder training rows; an inner fit uses (K-2)/(K-1) of them.
total <- length(cnt$sizes)
expected <- L * K * (K - 1) + K
cat("fits in total (inner + final):", total, "\n")
inner <- total - K
cat("expected inner:", L * K * (K - 1), "observed:", inner, "\n")
stopifnot(total == expected)
cat("PASS\n")
