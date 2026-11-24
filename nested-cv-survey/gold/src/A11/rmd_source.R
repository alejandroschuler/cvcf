library(glmnet)
library(rsample)

inner_rset <- function(dat, fold_id, v) {
  train_rows <- which(fold_id != v)
  dat_train <- dat[train_rows, , drop = FALSE]
  fid <- fold_id[train_rows]
  other <- setdiff(sort(unique(fold_id)), v)
  splits <- lapply(other, function(j) {
    make_splits(list(analysis = which(fid != j), assessment = which(fid == j)),
                data = dat_train)
  })
  manual_rset(splits, ids = paste0("Fold", other))
}

lambda_grid <- function(x, y, alpha, n_lambda = 40) {
  lambda_max <- max(abs(crossprod(scale(x), y - mean(y)))) / (nrow(x) * max(alpha, 0.05))
  exp(seq(log(lambda_max), log(lambda_max * 1e-3), length.out = n_lambda))
}

tune_enet <- function(rset, dat_train, y_col, alphas) {
  scores <- sapply(alphas, function(a) {
    lam <- lambda_grid(as.matrix(dat_train[, -y_col]), dat_train[[y_col]], a)
    rowMeans(sapply(rset$splits, function(s) {
      tr <- analysis(s)
      va <- assessment(s)
      fit <- glmnet(as.matrix(tr[, -y_col]), tr[[y_col]], alpha = a, lambda = lam)
      pred <- predict(fit, as.matrix(va[, -y_col]))
      colMeans((va[[y_col]] - pred)^2)
    }))
  })
  best <- arrayInd(which.min(scores), dim(scores))
  a_best <- alphas[best[2]]
  lam_best <- lambda_grid(as.matrix(dat_train[, -y_col]), dat_train[[y_col]], a_best)
  list(alpha = a_best, lambda = lam_best[best[1]], path = lam_best)
}

enet_test_error <- function(dat, y_col, fold_id, alphas = c(0, 0.5, 1)) {
  K <- max(fold_id)
  sq_err <- rep(NA_real_, nrow(dat))
  for (v in seq_len(K)) {
    train <- dat[fold_id != v, ]
    test <- dat[fold_id == v, ]
    rset <- inner_rset(dat, fold_id, v)
    best <- tune_enet(rset, train, y_col, alphas)
    fit <- glmnet(as.matrix(train[, -y_col]), train[[y_col]], alpha = best$alpha,
                  lambda = best$path)
    pred <- predict(fit, as.matrix(test[, -y_col]), s = best$lambda)
    sq_err[fold_id == v] <- (test[[y_col]] - pred)^2
  }
  c(rmse = sqrt(mean(sq_err)), se_mse = sd(sq_err) / sqrt(length(sq_err)))
}

set.seed(8)
expr <- read.csv("data/processed/expression_panel.csv")
fold_id <- sample(rep(1:5, length.out = nrow(expr)))
enet_test_error(expr, which(names(expr) == "response"), fold_id)
