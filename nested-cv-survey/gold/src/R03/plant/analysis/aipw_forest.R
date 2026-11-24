library(ranger)

fit_forest <- function(dat, min_node) {
  ranger(y ~ ., data = dat, num.trees = 150, min.node.size = min_node, num.threads = 1)
}

forest_pred <- function(fit, newdat) predict(fit, data = newdat)$predictions

crossfit_aipw <- function(dat, K = 5, settings = c(5, 20, 60), fit_fun = fit_forest, seed = 3) {
  n <- nrow(dat)
  set.seed(seed)
  fold_id <- sample(rep_len(seq_len(K), n))
  idx <- lapply(seq_len(K), function(k) which(fold_id == k))
  pairs <- combn(K, 2, simplify = FALSE)

  pair_loss <- lapply(pairs, function(p) {
    train <- dat[!(fold_id %in% p), ]
    lapply(settings, function(s) {
      fit <- fit_fun(train, s)
      vapply(p, function(k) mean((dat$y[idx[[k]]] - forest_pred(fit, dat[idx[[k]], ]))^2), numeric(1))
    })
  })

  inner_loss <- function(v, j, s) {
    p <- sort(c(v, j))
    hit <- which(vapply(pairs, function(q) all(q == p), logical(1)))
    pair_loss[[hit]][[s]][match(j, p)]
  }

  psi <- numeric(n)
  chosen <- integer(K)
  for (v in seq_len(K)) {
    others <- setdiff(seq_len(K), v)
    score <- vapply(seq_along(settings), function(s) {
      mean(vapply(others, function(j) inner_loss(v, j, s), numeric(1)))
    }, numeric(1))
    chosen[v] <- which.min(score)

    train <- dat[fold_id != v, ]
    test <- dat[idx[[v]], ]
    out_fit <- fit_fun(train, settings[chosen[v]])
    mu1 <- forest_pred(out_fit, transform(test, a = 1))
    mu0 <- forest_pred(out_fit, transform(test, a = 0))
    ps_fit <- glm(a ~ . - y, family = binomial, data = train)
    e <- pmin(pmax(predict(ps_fit, newdata = test, type = "response"), 0.02), 0.98)
    psi[idx[[v]]] <- mu1 - mu0 + test$a * (test$y - mu1) / e -
      (1 - test$a) * (test$y - mu0) / (1 - e)
  }
  list(ate = mean(psi), se = sd(psi) / sqrt(n), chosen = settings[chosen])
}

if (sys.nframe() == 0L) {
  set.seed(5)
  n <- 700
  dat <- data.frame(matrix(rnorm(n * 5), n, 5))
  names(dat) <- paste0("x", 1:5)
  dat$a <- rbinom(n, 1, plogis(0.6 * dat$x1 - 0.4 * dat$x2))
  dat$y <- 1 + dat$a * (1 + 0.5 * dat$x3) + sin(dat$x1) + dat$x2^2 + rnorm(n)
  dat <- dat[, c("y", "a", paste0("x", 1:5))]
  res <- crossfit_aipw(dat)
  cat(sprintf("ATE %.3f (se %.3f)\n", res$ate, res$se))
}
