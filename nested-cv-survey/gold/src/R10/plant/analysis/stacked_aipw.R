# AIPW estimate of the average treatment effect. The outcome regression is a stack of
# three learners (linear model, additive model, boosted trees). The rows are cut into
# K parts and part v is the outer part, where the estimator is evaluated. Stacking
# weights for part v are fitted on the other parts, using predictions from fits that
# leave out part v and the part being predicted. Those fits are memoised on the sorted
# pair of parts, so part v and part j share one fit.
library(memoise)
library(mgcv)
library(xgboost)

base_names <- c("lm", "gam", "xgb")

fit_base <- function(m, dat) {
  switch(m,
    lm = lm(y ~ ., data = dat),
    gam = gam(y ~ s(x1) + s(x2) + x3 + a, data = dat),
    xgb = xgb.train(
      params = list(max_depth = 3, eta = 0.15, nthread = 1, objective = "reg:squarederror"),
      data = xgb.DMatrix(as.matrix(dat[, c("a", "x1", "x2", "x3")]), label = dat$y),
      nrounds = 60, verbose = 0
    )
  )
}

predict_base <- function(m, fit, dat) {
  if (m == "xgb") {
    predict(fit, xgb.DMatrix(as.matrix(dat[, c("a", "x1", "x2", "x3")])))
  } else {
    as.numeric(predict(fit, newdata = dat))
  }
}

nn_weights <- function(P, y) {
  obj <- function(w) sum((y - P %*% w)^2)
  w <- optim(rep(1 / ncol(P), ncol(P)), obj, method = "L-BFGS-B", lower = 0, upper = 1)$par
  w / sum(w)
}

stacked_aipw <- function(dat, K = 5, fit_fun = fit_base, seed = 14) {
  n <- nrow(dat)
  set.seed(seed)
  part <- sample(rep_len(seq_len(K), n))

  pair_pred <- memoise(function(p, q, m) {
    fit <- fit_fun(m, dat[!(part %in% c(p, q)), ])
    list(first = predict_base(m, fit, dat[part == p, ]),
         second = predict_base(m, fit, dat[part == q, ]))
  })

  psi <- numeric(n)
  for (v in seq_len(K)) {
    P <- NULL
    yy <- NULL
    for (j in setdiff(seq_len(K), v)) {
      lo <- min(v, j)
      hi <- max(v, j)
      pj <- sapply(base_names, function(m) pair_pred(lo, hi, m)[[if (j == lo) "first" else "second"]])
      P <- rbind(P, pj)
      yy <- c(yy, dat$y[part == j])
    }
    w <- nn_weights(P, yy)

    train <- dat[part != v, ]
    test <- dat[part == v, ]
    fits <- lapply(base_names, function(m) fit_fun(m, train))
    stack_at <- function(a_val) {
      d <- transform(test, a = a_val)
      as.numeric(sapply(seq_along(base_names), function(i) predict_base(base_names[i], fits[[i]], d)) %*% w)
    }
    mu1 <- stack_at(1)
    mu0 <- stack_at(0)
    ps <- glm(a ~ x1 + x2 + x3, family = binomial, data = train)
    e <- pmin(pmax(predict(ps, newdata = test, type = "response"), 0.02), 0.98)
    psi[part == v] <- mu1 - mu0 + test$a * (test$y - mu1) / e - (1 - test$a) * (test$y - mu0) / (1 - e)
  }
  c(ate = mean(psi), se = sd(psi) / sqrt(n))
}

if (sys.nframe() == 0L) {
  set.seed(33)
  n <- 700
  dat <- data.frame(x1 = rnorm(n), x2 = rnorm(n), x3 = rbinom(n, 1, 0.5))
  dat$a <- rbinom(n, 1, plogis(0.5 * dat$x1 - 0.3 * dat$x3))
  dat$y <- with(dat, 0.5 + a * (1 + 0.3 * x2) + sin(x1) + x2^2 / 2 + x3 + rnorm(n))
  dat <- dat[, c("y", "a", "x1", "x2", "x3")]
  print(stacked_aipw(dat))
}
