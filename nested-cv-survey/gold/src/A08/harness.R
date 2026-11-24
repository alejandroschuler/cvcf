suppressMessages(library(SuperLearner))
source("plant/R/crossfit_mar_mean.R")
cnt <- new.env(); cnt$fold_fit <- 0; cnt$full_fit <- 0
# counting wrappers around real learners; a full-data fit has newX == X rows, a fold fit does not
make_counted <- function(base) {
  function(Y, X, newX, family, ...) {
    if (nrow(X) == nrow(newX)) cnt$full_fit <- cnt$full_fit + 1 else cnt$fold_fit <- cnt$fold_fit + 1
    base(Y = Y, X = X, newX = newX, family = family, ...)
  }
}
SL.cnt_glm <- make_counted(SL.glm)
SL.cnt_glmnet <- make_counted(SL.glmnet)
SL.cnt_mean <- make_counted(SL.mean)
set.seed(3)
n <- 500; K <- 5; L <- 3
x <- data.frame(a = rnorm(n), b = rnorm(n), c = rnorm(n))
resp <- rbinom(n, 1, plogis(0.5 + 0.5 * x$a))
y <- ifelse(resp == 1, 1 + x$a + x$b^2 + rnorm(n), NA)
fold_id <- sample(rep(1:K, length.out = n))
res <- crossfit_mar_mean(x, y, resp, fold_id,
                         sl_library = c("SL.cnt_glm", "SL.cnt_glmnet", "SL.cnt_mean"))
cat("estimate:", round(res$estimate, 3), " (true mean about 2)\n")
cat("fold fits:", cnt$fold_fit, " full-data fits:", cnt$full_fit, "\n")
expected <- L * K * (K - 1)
cat("expected:", expected, "observed:", cnt$fold_fit, "\n")
stopifnot(cnt$fold_fit == expected)
cat("PASS\n")
