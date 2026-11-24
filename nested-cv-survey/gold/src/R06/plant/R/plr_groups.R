# Partially linear regression, estimated by cross-fitting over groups of rows.
# The penalty of the outcome regression is chosen inside each training set by
# validating on the other groups.

fit_outcome <- function(x, y, lambda) {
  glmnet::glmnet(x, y, alpha = 1, lambda = lambda)
}

outcome_mse <- function(fit, x, y) {
  mean((y - as.numeric(predict(fit, newx = x)))^2)
}

draw_groups <- function(n, G, seed) {
  set.seed(seed)
  sample(rep_len(seq_len(G), n))
}

# Loss on group j of the outcome fit that leaves out groups v and j.
# Results are stored under the sorted pair, so group v's request for j and
# group j's request for v are answered by the same fit.
make_pair_loss <- function(x, y, group, fit_fun) {
  store <- new.env()
  function(v, j, lambda) {
    pair <- sort(c(v, j))
    key <- paste(c(pair, lambda), collapse = "_")
    if (is.null(store[[key]])) {
      train <- !(group %in% pair)
      fit <- fit_fun(x[train, , drop = FALSE], y[train], lambda)
      store[[key]] <- vapply(pair, function(g) {
        rows <- group == g
        outcome_mse(fit, x[rows, , drop = FALSE], y[rows])
      }, numeric(1))
    }
    store[[key]][match(j, pair)]
  }
}

plr_crossfit <- function(x, y, a, G = 5, lambdas = c(0.4, 0.1, 0.02),
                         fit_fun = fit_outcome, seed = 17) {
  n <- nrow(x)
  group <- draw_groups(n, G, seed)
  pair_loss <- make_pair_loss(x, y, group, fit_fun)

  res_y <- res_a <- numeric(n)
  picked <- numeric(G)
  for (v in seq_len(G)) {
    score <- sapply(lambdas, function(l) {
      mean(sapply(setdiff(seq_len(G), v), function(j) pair_loss(v, j, l)))
    })
    picked[v] <- lambdas[which.min(score)]

    train <- group != v
    test <- group == v
    g_fit <- fit_fun(x[train, , drop = FALSE], y[train], picked[v])
    m_fit <- lm(a[train] ~ x[train, , drop = FALSE])
    res_y[test] <- y[test] - as.numeric(predict(g_fit, newx = x[test, , drop = FALSE]))
    res_a[test] <- a[test] - cbind(1, x[test, , drop = FALSE]) %*% coef(m_fit)
  }
  theta <- sum(res_a * res_y) / sum(res_a^2)
  psi <- res_a * (res_y - theta * res_a)
  se <- sqrt(mean(psi^2) / mean(res_a^2)^2 / n)
  list(theta = theta, se = se, lambda = picked)
}
