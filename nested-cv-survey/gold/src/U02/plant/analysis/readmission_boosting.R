library(xgboost)

# Outer loop: K-fold estimate of the AUC of a boosted classifier.
# Inner step: 20% of each outer training set is drawn at random and used only to
# stop the boosting early. The outer fold is never seen during fitting.
auc_rank <- function(score, label) {
  r <- rank(score)
  n1 <- sum(label == 1)
  n0 <- sum(label == 0)
  (sum(r[label == 1]) - n1 * (n1 + 1) / 2) / (n1 * n0)
}

boosted_auc <- function(df, outcome, fold_id, holdout_frac = 0.2, max_rounds = 400) {
  K <- max(fold_id)
  covars <- setdiff(names(df), outcome)
  X <- as.matrix(df[, covars])
  y <- df[[outcome]]
  auc <- numeric(K)
  rounds <- integer(K)
  for (k in seq_len(K)) {
    train <- which(fold_id != k)
    test <- which(fold_id == k)
    # random inner holdout, drawn again inside every outer training set
    stop_rows <- sample(train, size = round(holdout_frac * length(train)))
    fit_rows <- setdiff(train, stop_rows)
    dtrain <- xgb.DMatrix(X[fit_rows, ], label = y[fit_rows])
    dstop <- xgb.DMatrix(X[stop_rows, ], label = y[stop_rows])
    bst <- xgb.train(list(objective = "binary:logistic", eval_metric = "logloss",
                          eta = 0.1, max_depth = 2, nthread = 1),
                     dtrain, nrounds = max_rounds, evals = list(holdout = dstop),
                     early_stopping_rounds = 15, verbose = 0)
    rounds[k] <- xgb.get.num.boosted.rounds(bst)
    p <- predict(bst, X[test, ], iterationrange = c(1, as.integer(xgb.attr(bst, "best_iteration")) + 2))
    auc[k] <- auc_rank(p, y[test])
  }
  list(auc = auc, mean_auc = mean(auc), rounds = rounds)
}

set.seed(101)
adm <- read.csv("data/processed/readmissions.csv")
K <- 5
fold_id <- sample(rep(seq_len(K), length.out = nrow(adm)))
res <- boosted_auc(adm, "readmit_30d", fold_id)
cat(sprintf("mean AUC %.3f over %d folds\n", res$mean_auc, K))
