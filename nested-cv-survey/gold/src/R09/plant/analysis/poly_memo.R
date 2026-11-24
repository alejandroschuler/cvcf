library(memoise)
library(purrr)

fit_poly <- function(dat, degree) {
  lm(y ~ poly(x1, degree) + poly(x2, degree) + x3, data = dat)
}

mse_on <- function(fit, d) mean((d$y - predict(fit, newdata = d))^2)

memo_poly_error <- function(dat, K = 5, degrees = 1:3, fit_fun = fit_poly, seed = 6) {
  n <- nrow(dat)
  set.seed(seed)
  fold <- sample(rep_len(seq_len(K), n))

  pair_fit <- memoise(function(a, b, degree) {
    fit <- fit_fun(dat[!(fold %in% c(a, b)), ], degree)
    c(mse_on(fit, dat[fold == a, ]), mse_on(fit, dat[fold == b, ]))
  })
  inner_mse <- function(v, j, degree) {
    pair_fit(min(v, j), max(v, j), degree)[[if (j < v) 1 else 2]]
  }

  map_dfr(seq_len(K), function(v) {
    score <- map_dbl(degrees, function(d) {
      mean(map_dbl(setdiff(seq_len(K), v), inner_mse, v = v, degree = d))
    })
    best <- degrees[which.min(score)]
    fit <- fit_fun(dat[fold != v, ], best)
    data.frame(fold = v, degree = best, mse = mse_on(fit, dat[fold == v, ]))
  })
}

if (sys.nframe() == 0L) {
  set.seed(9)
  n <- 500
  dat <- data.frame(x1 = rnorm(n), x2 = runif(n, -1, 1), x3 = rbinom(n, 1, 0.4))
  dat$y <- with(dat, x1^2 - x1 + 2 * x2^3 + x3 + rnorm(n, sd = 0.5))
  res <- memo_poly_error(dat)
  print(res)
  cat("mean test mse:", round(mean(res$mse), 3), "\n")
}
