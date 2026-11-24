library(caret)
library(ranger)

rf_nested_rmse <- function(dat, outcome, group_id, model = "ranger",
                           mtry_grid = c(2, 4, 6)) {
  G <- max(group_id)
  grid <- expand.grid(mtry = mtry_grid, splitrule = "variance", min.node.size = 5)
  sq_err <- rep(NA_real_, nrow(dat))
  for (g in seq_len(G)) {
    held <- which(group_id == g)
    kept <- setdiff(seq_len(nrow(dat)), held)
    gid_kept <- group_id[kept]
    others <- setdiff(seq_len(G), g)
    fit_rows <- lapply(others, function(h) which(gid_kept != h))
    val_rows <- lapply(others, function(h) which(gid_kept == h))
    names(fit_rows) <- names(val_rows) <- paste0("Rep", others)
    ctrl <- trainControl(method = "cv", index = fit_rows, indexOut = val_rows,
                         savePredictions = "none")
    fit <- train(x = dat[kept, setdiff(names(dat), outcome)], y = dat[[outcome]][kept],
                 method = model, tuneGrid = grid, trControl = ctrl, num.trees = 200)
    pred <- predict(fit, dat[held, setdiff(names(dat), outcome)])
    sq_err[held] <- (dat[[outcome]][held] - pred)^2
  }
  c(rmse = sqrt(mean(sq_err)), se_mse = sd(sq_err) / sqrt(length(sq_err)))
}

set.seed(5)
housing <- read.csv("data/processed/housing_prices.csv")
G <- 5
group_id <- sample(rep(seq_len(G), length.out = nrow(housing)))
print(rf_nested_rmse(housing, "log_price", group_id))
