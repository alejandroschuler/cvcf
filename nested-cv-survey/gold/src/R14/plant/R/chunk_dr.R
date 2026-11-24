fit_nuisance <- function(kind, dat) {
  switch(kind,
    pi = glm(a ~ x1 + x2 + x3 + x4, family = binomial, data = dat),
    mu = ranger::ranger(y ~ ., data = dat, num.trees = 100, min.node.size = 15, num.threads = 1)
  )
}

nuisance_on <- function(fit, kind, d) {
  if (kind == "pi") {
    list(pi = as.numeric(predict(fit, newdata = d, type = "response")))
  } else {
    list(mu1 = predict(fit, data = transform(d, a = 1))$predictions,
         mu0 = predict(fit, data = transform(d, a = 0))$predictions)
  }
}

cached_pair <- function(kind, a, b, dat, chunk, cache_dir, fit_fun) {
  path <- file.path(cache_dir, sprintf("%s_%d_%d.rds", kind, a, b))
  if (file.exists(path)) return(readRDS(path))
  fit <- fit_fun(kind, dat[!(chunk %in% c(a, b)), ])
  out <- list(nuisance_on(fit, kind, dat[chunk == a, ]),
              nuisance_on(fit, kind, dat[chunk == b, ]))
  saveRDS(out, path)
  out
}

dr_cate_chunks <- function(dat, K = 5, cache_dir = "cache/nuisance", fit_fun = fit_nuisance, seed = 52) {
  dir.create(cache_dir, recursive = TRUE, showWarnings = FALSE)
  n <- nrow(dat)
  set.seed(seed)
  chunk <- sample(rep_len(seq_len(K), n))
  tau <- numeric(n)

  for (v in seq_len(K)) {
    stage2 <- do.call(rbind, lapply(setdiff(seq_len(K), v), function(j) {
      lo <- min(v, j)
      hi <- max(v, j)
      side <- if (j == lo) 1 else 2
      nu <- c(cached_pair("pi", lo, hi, dat, chunk, cache_dir, fit_fun)[[side]],
              cached_pair("mu", lo, hi, dat, chunk, cache_dir, fit_fun)[[side]])
      d <- dat[chunk == j, ]
      ps <- pmin(pmax(nu$pi, 0.02), 0.98)
      mua <- ifelse(d$a == 1, nu$mu1, nu$mu0)
      cbind(d[, c("x1", "x2", "x3", "x4")],
            phi = (d$a - ps) / (ps * (1 - ps)) * (d$y - mua) + nu$mu1 - nu$mu0)
    }))
    fit2 <- lm(phi ~ x1 + x2 + x3 + x4, data = stage2)
    tau[chunk == v] <- predict(fit2, newdata = dat[chunk == v, ])
  }
  list(tau = tau, ate = mean(tau), chunk = chunk)
}
