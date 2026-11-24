get_fn <- function(path, name) {
  for (e in parse(path, keep.source = TRUE)) {
    if (is.call(e) && as.character(e[[1]]) %in% c("<-", "=") && identical(as.character(e[[2]]), name)) return(eval(e, new.env()))
  }
  stop("function not found")
}
cvf <- get_fn("files/R/ParetoElnet.R", "cvParetoElnet")
nuis_sizes <- integer(0)
env <- new.env(parent = globalenv())
env$quiet <- function(x, ...) x
env$cor <- function(x, y = NULL, ...) {
  if (is.null(y) && is.matrix(x)) nuis_sizes <<- c(nuis_sizes, nrow(x))
  stats::cor(x, y, ...)
}
env$ParetoElnet <- function(prop, sr, d, R, Spac, alpha.param, lambda.param, graph) {
  stopifnot(length(d) == nrow(R) - 1, all(is.finite(R)))
  w <- matrix(runif(3 * length(d)), 3, length(d)); list(Pareto_Xmat = w / rowSums(w))
}
environment(cvf) <- env
K <- 5; n <- 400; p <- 4
set.seed(1)
x <- matrix(rnorm(n * p), n, p); race <- rbinom(n, 1, 0.5)
perf <- x %*% c(1, .5, 0, 0) + rnorm(n)
data <- cbind(x, perf, race)
res <- cvf(data, prop = 0.25, sr = 0.1, k = K, rep = 1, Spac = 5, alpha.grid = c(0, 1), lambda.grid = c(0, 0.1))
inner_size <- n * (K - 2) / K
observed <- sum(nuis_sizes == inner_size)
expected <- K * (K - 1) / 2
cat("nuisance fits (R and d, one per pair):", observed, " other full-data cor calls:", sum(nuis_sizes != inner_size), " expected:", expected, "\n")
print(res$alpha); print(dim(res$weights))
stopifnot(observed == expected, !is.null(res$weights))
cat("PASS\n")
