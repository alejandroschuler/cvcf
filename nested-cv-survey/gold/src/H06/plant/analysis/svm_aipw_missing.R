library(e1071)

svm_fit <- function(x, y, cost) svm(x, y, type = "eps-regression", kernel = "radial", cost = cost)

crossfit_mean_svm <- function(x, y, resp, fold_id, costs = c(0.5, 2, 8), fit_fun = svm_fit) {
  K <- max(fold_id)
  psi <- numeric(length(y))
  for (v in seq_len(K)) {
    test <- which(fold_id == v)
    train <- which(fold_id != v & resp == 1)
    all_train <- which(fold_id != v)

    set.seed(1)
    inner_id <- sample(rep(seq_len(K - 1), length.out = length(train)))
    err <- numeric(length(costs))
    for (i in seq_len(K - 1)) {
      for (c_idx in seq_along(costs)) {
        f <- fit_fun(x[train[inner_id != i], ], y[train[inner_id != i]], costs[c_idx])
        err[c_idx] <- err[c_idx] + sum((y[train[inner_id == i]] - predict(f, x[train[inner_id == i], ]))^2)
      }
    }
    f <- fit_fun(x[train, ], y[train], costs[which.min(err)])
    mu <- predict(f, x[test, ])
    dat <- data.frame(r = resp[all_train], x[all_train, ])
    pi_hat <- predict(glm(r ~ ., data = dat, family = binomial()),
                      newdata = data.frame(x[test, ]), type = "response")
    r <- resp[test]
    psi[test] <- mu + r / pi_hat * (ifelse(r == 1, y[test], 0) - mu)
  }
  c(estimate = mean(psi), se = sd(psi) / sqrt(length(psi)))
}

set.seed(2025)
dat <- read.csv("data/processed/panel_wave2.csv")
xm <- as.matrix(dat[, c("age", "tenure", "hours", "region_score")])
fold_id <- sample(rep(1:5, length.out = nrow(dat)))
print(crossfit_mean_svm(xm, dat$wage, as.integer(!is.na(dat$wage)), fold_id))
