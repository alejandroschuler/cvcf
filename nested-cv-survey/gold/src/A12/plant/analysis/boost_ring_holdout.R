library(xgboost)

boost_ring_rmse <- function(x, y, part_id, nrounds = 500, patience = 20) {
  P <- max(part_id)
  pred <- numeric(length(y))
  best_iter <- integer(P)
  params <- list(objective = "reg:squarederror", eta = 0.05, max_depth = 3,
                 subsample = 0.8, colsample_bytree = 0.8, nthread = 1)
  for (p in seq_len(P)) {
    stop_part <- (p %% P) + 1
    fit_rows <- which(part_id != p & part_id != stop_part)
    stop_rows <- which(part_id == stop_part)
    dfit <- xgb.DMatrix(x[fit_rows, , drop = FALSE], label = y[fit_rows])
    dstop <- xgb.DMatrix(x[stop_rows, , drop = FALSE], label = y[stop_rows])
    bst <- xgb.train(params, dfit, nrounds = nrounds, evals = list(stop = dstop),
                     early_stopping_rounds = patience, verbose = 0)
    best_iter[p] <- xgb.attr(bst, "best_iteration") |> as.integer()
    test_rows <- which(part_id == p)
    pred[test_rows] <- predict(bst, x[test_rows, , drop = FALSE],
                               iterationrange = c(1, best_iter[p] + 2))
  }
  list(rmse = sqrt(mean((y - pred)^2)), best_iter = best_iter)
}

set.seed(31)
sensor <- read.csv("data/processed/sensor_readings.csv")
P <- 6
part_id <- sample(rep(seq_len(P), length.out = nrow(sensor)))
feat <- as.matrix(sensor[, setdiff(names(sensor), "yield")])
out <- boost_ring_rmse(feat, sensor$yield, part_id)
cat(sprintf("RMSE %.3f, best iterations: %s\n", out$rmse, paste(out$best_iter, collapse = " ")))
