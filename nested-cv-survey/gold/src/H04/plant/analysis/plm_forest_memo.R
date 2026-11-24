library(ranger)
library(memoise)

forest_fit <- function(x_tr, y_tr, mtry) {
  ranger(x = x_tr, y = y_tr, num.trees = 150, mtry = mtry, min.node.size = 5)
}

# Partially linear model: residual-on-residual estimate of the effect of a on y.
# The outcome regression is a random forest whose mtry is picked on inner blocks.
# fit_fun is memoised so that a repeated request for the same data and mtry is
# answered from the cache. Inner blocks are drawn again with sample() inside each
# outer training set, so the training matrices differ from one outer block to the next.
plm_forest <- function(x, a, y, block_id, mtry_grid = c(2, 4, 6), fit_fun = forest_fit) {
  B <- max(block_id)
  fit_memo <- memoise(fit_fun)
  res_y <- numeric(length(y))
  res_a <- numeric(length(y))
  for (b in seq_len(B)) {
    test <- which(block_id == b)
    train <- which(block_id != b)
    inner_id <- sample(rep(seq_len(B - 1), length.out = length(train)))
    risk <- setNames(numeric(length(mtry_grid)), mtry_grid)
    for (i in seq_len(B - 1)) {
      tr_i <- train[inner_id != i]
      va_i <- train[inner_id == i]
      for (m in mtry_grid) {
        f <- fit_memo(x[tr_i, ], y[tr_i], m)
        pr <- predict(f, x[va_i, ])$predictions
        risk[as.character(m)] <- risk[as.character(m)] + sum((y[va_i] - pr)^2)
      }
    }
    m_star <- mtry_grid[which.min(risk)]
    f <- fit_memo(x[train, ], y[train], m_star)
    res_y[test] <- y[test] - predict(f, x[test, ])$predictions
    pa <- glm(a[train] ~ x[train, ], family = binomial())
    res_a[test] <- a[test] - plogis(cbind(1, x[test, ]) %*% coef(pa))
  }
  theta <- sum(res_a * res_y) / sum(res_a^2)
  se <- sqrt(mean((res_a * (res_y - theta * res_a))^2) / mean(res_a^2)^2 / length(y))
  list(theta = theta, se = se)
}

set.seed(404)
mob <- read.csv("data/processed/mobility_panel.csv")
xm <- as.matrix(mob[, grep("^w", names(mob))])
block_id <- sample(rep(1:5, length.out = nrow(mob)))
print(plm_forest(xm, mob$exposure, mob$outcome, block_id))
