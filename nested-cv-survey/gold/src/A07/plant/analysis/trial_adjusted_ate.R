library(glmnet)

crossfit_ate <- function(x, y, a, fold_id) {
  K <- max(fold_id)
  psi <- numeric(length(y))
  design <- function(x, a) cbind(x, a = a, x * a)
  for (v in seq_len(K)) {
    idx_v <- which(fold_id == v)
    tr_fold <- fold_id[-idx_v]
    inner_id <- match(tr_fold, sort(unique(tr_fold)))
    fit <- cv.glmnet(design(x[-idx_v, , drop = FALSE], a[-idx_v]), y[-idx_v],
                     foldid = inner_id, alpha = 1)
    xv <- x[idx_v, , drop = FALSE]
    mu1 <- as.numeric(predict(fit, design(xv, rep(1, length(idx_v))), s = "lambda.min"))
    mu0 <- as.numeric(predict(fit, design(xv, rep(0, length(idx_v))), s = "lambda.min"))
    p <- mean(a[-idx_v])
    av <- a[idx_v]
    yv <- y[idx_v]
    psi[idx_v] <- mu1 - mu0 + av / p * (yv - mu1) - (1 - av) / (1 - p) * (yv - mu0)
  }
  list(estimate = mean(psi), se = sd(psi) / sqrt(length(psi)))
}

set.seed(2024)
trial <- read.csv("data/processed/trial_baseline.csv")
xmat <- as.matrix(trial[, grep("^x", names(trial))])
K <- 5
fold_id <- sample(rep(seq_len(K), length.out = nrow(trial)))
res <- crossfit_ate(xmat, trial$outcome, trial$arm, fold_id)
cat(sprintf("ATE %.3f (SE %.3f)\n", res$estimate, res$se))
