# Cross-fitted AIPW estimate of the mean outcome when some outcomes are missing at random.
# The outcome regression is a SuperLearner fit on the responders in the training rows.
library(SuperLearner)

# Rows of the responders that sit in each fold, as positions inside the responder training set.
inner_valid_rows <- function(fold_id_train, resp_train, other_folds) {
  pos <- which(resp_train == 1)
  lapply(other_folds, function(j) which(fold_id_train[pos] == j))
}

crossfit_mar_mean <- function(x, y, resp, fold_id,
                              sl_library = c("SL.glm", "SL.glmnet", "SL.mean")) {
  K <- max(fold_id)
  x <- as.data.frame(x)
  psi <- numeric(length(y))
  for (v in seq_len(K)) {
    test <- which(fold_id == v)
    train <- which(fold_id != v)
    other <- setdiff(seq_len(K), v)

    # Outcome model: the SuperLearner validation sets are the other K-1 outer folds,
    # so the ensemble weights are chosen with the same folds used by the outer loop.
    train_resp <- train[resp[train] == 1]
    sl <- SuperLearner(Y = y[train_resp], X = x[train_resp, , drop = FALSE],
                       family = gaussian(), SL.library = sl_library,
                       cvControl = list(V = K - 1,
                                        validRows = inner_valid_rows(fold_id[train], resp[train], other)),
                       verbose = FALSE)
    mu <- as.numeric(predict(sl, newdata = x[test, , drop = FALSE])$pred)

    # Response model: a plain logistic regression, no tuning step.
    resp_dat <- data.frame(resp = resp[train], x[train, , drop = FALSE])
    pi_fit <- glm(resp ~ ., data = resp_dat, family = binomial())
    pi_hat <- predict(pi_fit, newdata = x[test, , drop = FALSE], type = "response")
    r <- resp[test]
    yy <- ifelse(r == 1, y[test], 0)
    psi[test] <- mu + r / pi_hat * (yy - mu)
  }
  list(estimate = mean(psi), se = sd(psi) / sqrt(length(psi)))
}
