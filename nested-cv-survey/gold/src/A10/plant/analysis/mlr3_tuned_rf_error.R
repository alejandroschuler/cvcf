library(mlr3)
library(mlr3learners)
library(mlr3tuning)
library(paradox)

lgr::get_logger("mlr3")$set_threshold("warn")
lgr::get_logger("bbotk")$set_threshold("warn")

tuned_rf_test_error <- function(dat, target, fold_id,
                                learner = lrn("regr.ranger", num.trees = 200),
                                space = ps(mtry = p_int(2, 6))) {
  K <- max(fold_id)
  task <- as_task_regr(dat, target = target, id = "outcome")
  sq_err <- rep(NA_real_, nrow(dat))
  for (v in seq_len(K)) {
    test_rows <- which(fold_id == v)
    train_rows <- which(fold_id != v)

    # Inner resampling: a custom split of the outer training rows. The validation set
    # of each inner iteration is one of the other K-1 outer folds, and the rest of the
    # training rows are used for fitting.
    other <- setdiff(seq_len(K), v)
    train_ids <- lapply(other, function(j) train_rows[fold_id[train_rows] != j])
    valid_ids <- lapply(other, function(j) train_rows[fold_id[train_rows] == j])
    task_train <- task$clone()$filter(train_rows)
    inner <- rsmp("custom")
    inner$instantiate(task_train, train_sets = train_ids, test_sets = valid_ids)

    at <- AutoTuner$new(
      tuner = tnr("grid_search", resolution = 3),
      learner = learner$clone(deep = TRUE),
      resampling = inner,
      measure = msr("regr.mse"),
      search_space = space,
      terminator = trm("none")
    )
    at$train(task_train)
    pred <- at$predict(task, row_ids = test_rows)
    sq_err[test_rows] <- (pred$truth - pred$response)^2
  }
  c(rmse = sqrt(mean(sq_err)), se_mse = sd(sq_err) / sqrt(length(sq_err)))
}

set.seed(21)
energy <- read.csv("data/processed/building_energy.csv")
K <- 5
fold_id <- sample(rep(seq_len(K), length.out = nrow(energy)))
print(tuned_rf_test_error(energy, "heating_load", fold_id))
