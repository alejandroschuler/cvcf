library(splines)

fit_spline <- function(dat, df) {
  lm(y ~ ns(x1, df) + ns(x2, df) + x3 + x4, data = dat)
}

nested_spline_error <- function(dat, K = 5, grid = c(2, 4, 7), fit_fun = fit_spline, seed = 99) {
  n <- nrow(dat)
  set.seed(seed)
  fold <- sample(rep_len(1:K, n))
  cache <- new.env()

  inner_loss <- function(v, j, df) {
    key <- paste(c(sort(c(v, j)), df), collapse = "_")
    if (is.null(cache[[key]])) {
      pair <- sort(c(v, j))
      fit <- fit_fun(dat[!(fold %in% pair), ], df)
      cache[[key]] <- sapply(pair, function(k) {
        d <- dat[fold == k, ]
        mean((d$y - predict(fit, newdata = d))^2)
      })
      names(cache[[key]]) <- pair
    }
    cache[[key]][[as.character(j)]]
  }

  out <- data.frame(fold = 1:K, df = NA, mse = NA)
  for (v in 1:K) {
    score <- sapply(grid, function(df) mean(sapply(setdiff(1:K, v), inner_loss, v = v, df = df)))
    best <- grid[which.min(score)]
    fit <- fit_fun(dat[fold != v, ], best)
    d <- dat[fold == v, ]
    out$df[v] <- best
    out$mse[v] <- mean((d$y - predict(fit, newdata = d))^2)
  }
  out
}
