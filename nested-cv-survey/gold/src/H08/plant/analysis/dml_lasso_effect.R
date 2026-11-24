library(glmnet)

# Cross-fitted partially linear model for the effect of exposure a on outcome y.
# Both nuisance functions (E[y | x] and E[a | x]) are lasso fits with cv.glmnet.
# cv.glmnet picks lambda with its own random internal folds, drawn inside the training
# rows of each outer fold. It does not use the outer fold labels.
# Inside one cv.glmnet call, glmnet fits the whole lambda path in one pass and uses
# the solution at one lambda as the warm start for the next lambda on the grid.
dml_lasso <- function(x, a, y, fold_id) {
  K <- max(fold_id)
  res_y <- numeric(length(y))
  res_a <- numeric(length(y))
  for (v in seq_len(K)) {
    test <- which(fold_id == v)
    train <- which(fold_id != v)
    fit_y <- cv.glmnet(x[train, ], y[train], nfolds = 5)
    fit_a <- cv.glmnet(x[train, ], a[train], nfolds = 5)
    res_y[test] <- y[test] - as.numeric(predict(fit_y, x[test, ], s = "lambda.min"))
    res_a[test] <- a[test] - as.numeric(predict(fit_a, x[test, ], s = "lambda.min"))
  }
  theta <- sum(res_a * res_y) / sum(res_a^2)
  psi <- res_a * (res_y - theta * res_a)
  se <- sqrt(mean(psi^2) / mean(res_a^2)^2 / length(y))
  c(theta = theta, se = se)
}

set.seed(808)
dat <- read.csv("data/processed/exposure_study.csv")
x <- as.matrix(dat[, grep("^c[0-9]+$", names(dat))])
fold_id <- sample(rep(1:5, length.out = nrow(dat)))
print(dml_lasso(x, dat$exposure, dat$response, fold_id))
