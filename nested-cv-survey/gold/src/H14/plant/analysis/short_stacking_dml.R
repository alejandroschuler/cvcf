library(glmnet)
library(ranger)
library(nnls)

base_predictions <- function(x, y, fold_id) {
  K <- max(fold_id)
  P <- matrix(NA_real_, nrow(x), 3, dimnames = list(NULL, c("ridge", "forest", "linear")))
  for (v in seq_len(K)) {
    tr <- fold_id != v
    te <- fold_id == v
    P[te, "ridge"] <- as.numeric(predict(glmnet(x[tr, ], y[tr], alpha = 0, lambda = 0.1), x[te, ]))
    P[te, "forest"] <- predict(ranger(x = x[tr, ], y = y[tr], num.trees = 200), x[te, ])$predictions
    P[te, "linear"] <- as.numeric(cbind(1, x[te, ]) %*% coef(lm.fit(cbind(1, x[tr, ]), y[tr])))
  }
  P
}

short_stack_plm <- function(x, a, y, fold_id) {
  P <- base_predictions(x, y, fold_id)
  w <- nnls(P, y)$x
  w <- w / sum(w)
  m_hat <- as.numeric(P %*% w)
  K <- max(fold_id)
  a_hat <- numeric(length(a))
  for (v in seq_len(K)) {
    pa <- glm(a[fold_id != v] ~ x[fold_id != v, ], family = binomial())
    a_hat[fold_id == v] <- plogis(cbind(1, x[fold_id == v, ]) %*% coef(pa))
  }
  res_y <- y - m_hat
  res_a <- a - a_hat
  theta <- sum(res_a * res_y) / sum(res_a^2)
  se <- sqrt(mean((res_a * (res_y - theta * res_a))^2) / mean(res_a^2)^2 / length(y))
  list(theta = theta, se = se, weights = setNames(w, colnames(P)))
}

set.seed(1414)
cohort <- read.csv("data/processed/job_training.csv")
x <- as.matrix(cohort[, grep("^x", names(cohort))])
fold_id <- sample(rep(1:5, length.out = nrow(cohort)))
print(short_stack_plm(x, cohort$trained, cohort$earnings, fold_id))
