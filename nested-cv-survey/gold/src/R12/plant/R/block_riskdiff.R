# Cross-fitted AIPW estimate of a risk difference for a binary outcome.
# The rows form K blocks. Block v is the outer block: the estimating function is
# evaluated there with nuisance fits that did not use it. The ridge penalty of the
# outcome model is chosen on the other blocks. Training sets are subsetted with a
# logical index, so the rows keep their order and equal training sets give the same
# memoised fit, whichever block asks for it.

fit_ridge_logit <- function(dat, lambda) {
  glmnet::glmnet(as.matrix(dat[, c("a", "x1", "x2", "x3", "x4")]), dat$y,
                 family = "binomial", alpha = 0, lambda = lambda)
}

predict_risk <- function(fit, dat) {
  as.numeric(predict(fit, newx = as.matrix(dat[, c("a", "x1", "x2", "x3", "x4")]), type = "response"))
}

log_loss <- function(y, p) {
  p <- pmin(pmax(p, 1e-6), 1 - 1e-6)
  -mean(y * log(p) + (1 - y) * log(1 - p))
}

block_riskdiff <- function(dat, K = 5, lambdas = c(0.2, 0.02, 0.002),
                           fit_fun = fit_ridge_logit, seed = 41) {
  n <- nrow(dat)
  set.seed(seed)
  block <- sample(rep_len(seq_len(K), n))

  fit_memo <- memoise::memoise(function(train, lambda) fit_fun(train, lambda))

  psi <- numeric(n)
  chosen <- numeric(K)
  for (v in seq_len(K)) {
    score <- sapply(lambdas, function(l) {
      mean(sapply(setdiff(seq_len(K), v), function(j) {
        keep <- block != v & block != j
        fit <- fit_memo(dat[keep, ], l)
        d <- dat[block == j, ]
        log_loss(d$y, predict_risk(fit, d))
      }))
    })
    chosen[v] <- lambdas[which.min(score)]

    train <- dat[block != v, ]
    test <- dat[block == v, ]
    fit <- fit_fun(train, chosen[v])
    p1 <- predict_risk(fit, transform(test, a = 1))
    p0 <- predict_risk(fit, transform(test, a = 0))
    ps <- glm(a ~ x1 + x2 + x3 + x4, family = binomial, data = train)
    e <- pmin(pmax(predict(ps, newdata = test, type = "response"), 0.02), 0.98)
    psi[block == v] <- p1 - p0 + test$a * (test$y - p1) / e - (1 - test$a) * (test$y - p0) / (1 - e)
  }
  list(estimate = mean(psi), se = sd(psi) / sqrt(n), lambda = chosen)
}
