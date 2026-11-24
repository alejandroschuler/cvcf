library(mgcv)

fit_gam <- function(dat, k) {
  gam(y ~ s(x1, k = k) + s(x2, k = k) + x3, data = dat)
}

gam_mse <- function(fit, d) mean((d$y - as.numeric(predict(fit, newdata = d)))^2)

fano_lines <- list(c(1, 2, 4), c(2, 3, 5), c(3, 4, 6), c(4, 5, 7),
                   c(5, 6, 1), c(6, 7, 2), c(7, 1, 3))

fano_tuned_error <- function(dat, k_grid = c(3, 6, 10), fit_fun = fit_gam, seed = 23) {
  K <- 7
  n <- nrow(dat)
  set.seed(seed)
  fold <- sample(rep_len(1:K, n))
  fits <- new.env()

  line_fit <- function(l, k) {
    key <- paste0("line", l, "_k", k)
    if (is.null(fits[[key]])) {
      fits[[key]] <- fit_fun(dat[!(fold %in% fano_lines[[l]]), ], k)
    }
    fits[[key]]
  }

  out <- data.frame(fold = 1:K, k = NA, mse = NA)
  for (v in 1:K) {
    on_v <- which(sapply(fano_lines, function(L) v %in% L))
    score <- sapply(k_grid, function(k) {
      mean(sapply(on_v, function(l) {
        held <- setdiff(fano_lines[[l]], v)
        gam_mse(line_fit(l, k), dat[fold %in% held, ])
      }))
    })
    best <- k_grid[which.min(score)]
    fit <- fit_fun(dat[fold != v, ], best)
    out$k[v] <- best
    out$mse[v] <- gam_mse(fit, dat[fold == v, ])
  }
  out
}

if (sys.nframe() == 0L) {
  set.seed(29)
  n <- 700
  dat <- data.frame(x1 = runif(n, -3, 3), x2 = rnorm(n), x3 = rbinom(n, 1, 0.5))
  dat$y <- with(dat, sin(x1) * 2 + cos(2 * x2) + x3 + rnorm(n, sd = 0.6))
  res <- fano_tuned_error(dat)
  print(res)
}
