suppressMessages({library(targets); library(glmnet)})
K <- 5; L <- 3; n <- 600
tmp <- tempfile("tarproj"); dir.create(tmp)
file.copy(list.files("plant", full.names = TRUE, all.files = TRUE, no.. = TRUE), tmp, recursive = TRUE)
writeLines(c(
  ".real_fit <- fit_learner",
  "fit_learner <- function(x, y, lambda) {",
  "  cat(nrow(x), '\\n', file = Sys.getenv('FIT_LOG'), append = TRUE)",
  "  .real_fit(x, y, lambda)",
  "}"), file.path(tmp, "R", "zz_count.R"))
Sys.setenv(FIT_LOG = file.path(tmp, "fits.log"))
old <- setwd(tmp)
tar_make(reporter = "silent", callr_function = callr::r)
meta <- tar_meta(fields = c("name", "type", "error"))
print(meta[meta$name %in% c("pair_fit", "outer_res") | grepl("^(pair_fit|outer_res)_", meta$name), c("name", "type")], n = 50)
rep <- tar_read(error_report)
sizes <- as.integer(readLines(file.path(tmp, "fits.log")))
setwd(old)
observed <- sum(sizes == n * (K - 2) / K)
expected <- L * K * (K - 1) / 2
cat("outer fits:", sum(sizes == n * (K - 1) / K), " inner fits:", observed, " expected:", expected, "\n")
str(rep)
stopifnot(observed == expected, is.finite(rep$cv_error), all(is.na(meta$error)))
cat("PASS\n")
