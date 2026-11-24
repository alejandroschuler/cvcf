source("R/plr_groups.R")

set.seed(2)
n <- 900
p <- 12
x <- matrix(rnorm(n * p), n, p)
a <- as.numeric(x[, 1] * 0.7 - x[, 2] * 0.5 + rnorm(n))
y <- as.numeric(0.8 * a + 1.2 * x[, 1] + sin(x[, 3]) + x[, 4]^2 + rnorm(n))

fit <- plr_crossfit(x, y, a, G = 5)
cat(sprintf("theta = %.3f, se = %.3f\n", fit$theta, fit$se))
cat("selected penalties:", fit$lambda, "\n")
