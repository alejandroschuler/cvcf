# DR-learner for the conditional average treatment effect with nested cross-fitting.
# The rows are cut into K parts. Part v is the outer part: its effect estimates come
# from a second-stage regression that was trained on pseudo-outcomes of the other
# parts, and the nuisance functions behind those pseudo-outcomes never saw part v.

fit_nuisance <- function(kind, x, y, a) {
  switch(kind,
    mu0 = glmnet::glmnet(x[a == 0, , drop = FALSE], y[a == 0], alpha = 1, lambda = 0.03),
    mu1 = glmnet::glmnet(x[a == 1, , drop = FALSE], y[a == 1], alpha = 1, lambda = 0.03),
    pi  = glmnet::glmnet(x, a, family = "binomial", alpha = 0, lambda = 0.02)
  )
}

predict_nuisance <- function(fit, kind, x) {
  type <- if (kind == "pi") "response" else "link"
  as.numeric(predict(fit, newx = x, type = type))
}

dr_learner_nested <- function(x, y, a, K = 5, fit_fun = fit_nuisance, seed = 31) {
  n <- nrow(x)
  set.seed(seed)
  part <- sample(rep_len(seq_len(K), n))
  rows <- split(seq_len(n), part)
  kinds <- c("mu0", "mu1", "pi")

  # Table of pair fits. Entry [p, q] with p < q is trained on the K - 2 parts other than
  # p and q, and holds nuisance predictions on part p and on part q. Entry [p, q] is the
  # inner fit for outer part p (validated on q) and for outer part q (validated on p).
  pair_table <- matrix(list(), K, K)
  for (p in 1:(K - 1)) {
    for (q in (p + 1):K) {
      keep <- !(part %in% c(p, q))
      fits <- lapply(kinds, function(k) fit_fun(k, x[keep, , drop = FALSE], y[keep], a[keep]))
      names(fits) <- kinds
      on <- function(r) {
        sapply(kinds, function(k) predict_nuisance(fits[[k]], k, x[rows[[r]], , drop = FALSE]))
      }
      pair_table[[p, q]] <- list(on(p), on(q))
    }
  }

  tau_hat <- numeric(n)
  for (v in seq_len(K)) {
    pseudo <- list()
    for (j in setdiff(seq_len(K), v)) {
      ent <- pair_table[[min(v, j), max(v, j)]]
      nu <- ent[[if (j < v) 1 else 2]]
      yj <- y[rows[[j]]]
      aj <- a[rows[[j]]]
      ps <- pmin(pmax(nu[, "pi"], 0.02), 0.98)
      mua <- ifelse(aj == 1, nu[, "mu1"], nu[, "mu0"])
      pseudo[[length(pseudo) + 1]] <- data.frame(
        row = rows[[j]],
        phi = (aj - ps) / (ps * (1 - ps)) * (yj - mua) + nu[, "mu1"] - nu[, "mu0"]
      )
    }
    pseudo <- do.call(rbind, pseudo)
    stage2 <- lm(pseudo$phi ~ x[pseudo$row, , drop = FALSE])
    tau_hat[rows[[v]]] <- cbind(1, x[rows[[v]], , drop = FALSE]) %*% coef(stage2)
  }
  list(tau = tau_hat, ate = mean(tau_hat), part = part)
}
