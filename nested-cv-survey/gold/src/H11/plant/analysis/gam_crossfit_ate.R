library(mgcv)

crossfit_gam_ate <- function(dat, fold_id, smoother = "GCV.Cp") {
  K <- max(fold_id)
  psi <- numeric(nrow(dat))
  for (v in seq_len(K)) {
    train <- dat[fold_id != v, ]
    test <- dat[fold_id == v, ]
    f1 <- gam(y ~ s(age) + s(bmi) + s(sbp), data = train[train$trt == 1, ], method = smoother)
    f0 <- gam(y ~ s(age) + s(bmi) + s(sbp), data = train[train$trt == 0, ], method = smoother)
    ps <- gam(trt ~ s(age) + s(bmi) + s(sbp), data = train, family = binomial(), method = "REML")
    mu1 <- predict(f1, test)
    mu0 <- predict(f0, test)
    e <- predict(ps, test, type = "response")
    psi[fold_id == v] <- mu1 - mu0 + test$trt * (test$y - mu1) / e -
      (1 - test$trt) * (test$y - mu0) / (1 - e)
  }
  c(estimate = mean(psi), se = sd(psi) / sqrt(length(psi)))
}

set.seed(311)
bp <- read.csv("data/processed/bp_trial.csv")
fold_id <- sample(rep(1:5, length.out = nrow(bp)))
print(crossfit_gam_ate(bp, fold_id))
