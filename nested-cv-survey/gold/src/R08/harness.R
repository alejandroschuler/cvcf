suppressMessages(library(glmnet))
env <- new.env()
source("plant/R/dr_parts.R", local = env)
K <- 5
set.seed(1); n <- 400
x <- matrix(rnorm(n * 6), n, 6); a <- rbinom(n, 1, plogis(x[, 1])); y <- as.numeric(x[, 1] + a * (1 + x[, 2]) + rnorm(n))
real_fit <- env$fit_nuisance
log <- character(0)
env$fit_nuisance <- function(kind, x, y, a) { log <<- c(log, kind); real_fit(kind, x, y, a) }
res <- env$dr_learner_nested(x, y, a, K = K)
counts <- table(log)
print(counts)
expected <- K * (K - 1) / 2
cat("inner fits per nuisance expected:", expected, "\n")
stopifnot(all(counts == expected), length(counts) == 3, cor(res$tau, 1 + x[, 2]) > 0.5)
# run the driver chunks of the Rmd
ln <- readLines("plant/analysis/cate_parts.Rmd"); out <- character(); inside <- FALSE
for (l in ln) { if (grepl("^```\\{r", l)) inside <- TRUE else if (inside && grepl("^```\\s*$", l)) inside <- FALSE else if (inside) out <- c(out, l) }
old <- setwd("plant/analysis"); invisible(capture.output(eval(parse(text = out), envir = new.env()))); setwd(old)
cat("PASS\n")
