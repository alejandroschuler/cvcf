source("R/block_selection.R")

set.seed(7)
n <- 800
p <- 30
x <- matrix(rnorm(n * p), n, p)
colnames(x) <- paste0("z", seq_len(p))
y <- as.numeric(x[, 1:5] %*% c(2, -1.5, 1, 0.5, -0.5) + rnorm(n, sd = 1.5))

res <- block_penalty_selection(x, y, K = 5, alpha = 0.5)
print(res)
cat("estimated test mse:", round(mean(res$test_mse), 3), "\n")
