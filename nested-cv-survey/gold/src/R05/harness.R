rmd_code <- function(path, skip = character()) {
  ln <- readLines(path); out <- character(); inside <- FALSE; keep <- FALSE
  for (l in ln) {
    if (!inside && grepl("^```\\{r", l)) {
      lab <- sub("^```\\{r ?([^,}]*).*$", "\\1", l); inside <- TRUE; keep <- !(lab %in% skip)
    } else if (inside && grepl("^```\\s*$", l)) inside <- FALSE
    else if (inside && keep) out <- c(out, l)
  }
  out
}
code <- rmd_code("plant/analysis/spline_nested.Rmd", skip = "run-analysis")
writeLines(code, "rmd_source.R")
env <- new.env(); source("rmd_source.R", local = env)
K <- 5; L <- 3; n <- 400
set.seed(1)
dat <- data.frame(x1 = runif(n, -2, 2), x2 = runif(n, -2, 2), x3 = rnorm(n), x4 = rnorm(n))
dat$y <- sin(dat$x1) + dat$x2 + rnorm(n)
real_fit <- env$fit_spline
log <- integer(0)
env$fit_spline <- function(dat, df) { log <<- c(log, nrow(dat)); real_fit(dat, df) }
res <- env$nested_spline_error(dat, K = K)
observed <- sum(log == n * (K - 2) / K)
expected <- L * K * (K - 1) / 2
cat("outer fits:", sum(log == n * (K - 1) / K), " inner fits:", observed, " expected:", expected, "\n")
print(res)
# the driver chunk must run too
drv <- rmd_code("plant/analysis/spline_nested.Rmd")
invisible(capture.output(eval(parse(text = drv), envir = new.env())))
stopifnot(observed == expected, all(is.finite(res$mse)))
cat("PASS\n")
