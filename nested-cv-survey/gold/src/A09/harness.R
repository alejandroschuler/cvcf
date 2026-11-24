suppressMessages(library(caret))
load_defs <- function(file) {
  for (e in parse(file)) {
    if ((is.call(e) && identical(e[[1]], as.name("library"))) ||
        (is.call(e) && identical(e[[1]], as.name("<-")) && is.call(e[[3]]) && identical(e[[3]][[1]], as.name("function"))))
      eval(e, globalenv())
  }
}
load_defs("plant/analysis/rf_generalization_error.R")
cnt <- new.env(); cnt$sizes <- integer(0)
# custom caret model: the stock ranger model with a counting fit function
counted <- getModelInfo("ranger", regex = FALSE)[[1]]
base_fit <- counted$fit
counted$fit <- function(x, y, wts, param, lev, last, classProbs, ...) {
  cnt$sizes <- c(cnt$sizes, nrow(x))
  base_fit(x, y, wts, param, lev, last, classProbs, ...)
}
set.seed(2)
n <- 500; G <- 5; L <- 3
dat <- as.data.frame(matrix(rnorm(n * 8), n, 8)); names(dat) <- paste0("v", 1:8)
dat$y <- dat$v1 + dat$v2^2 + rnorm(n)
group_id <- sample(rep(1:G, length.out = n))
res <- rf_nested_rmse(dat, "y", group_id, model = counted, mtry_grid = c(2, 4, 6))
print(res)
inner <- sum(cnt$sizes < n * (G - 1) / G)
final <- sum(cnt$sizes == n * (G - 1) / G)
cat("inner fits:", inner, " final refits:", final, "\n")
expected <- L * G * (G - 1)
cat("expected:", expected, "observed:", inner, "\n")
stopifnot(inner == expected, final == G)
cat("PASS\n")
