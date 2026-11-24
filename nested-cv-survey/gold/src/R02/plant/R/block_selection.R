# Penalty selection and test error for the elastic net, with blocks of rows.
# Rows are cut into K disjoint blocks. Block v is the outer test set.

fit_path <- function(x, y, lambda, alpha) {
  glmnet::glmnet(x, y, alpha = alpha, lambda = lambda)
}

path_mse <- function(fit, x, y) {
  # squared error on every lambda of the path: one column per lambda
  colMeans((y - predict(fit, newx = x))^2)
}

assign_blocks <- function(n, K, seed = 1) {
  set.seed(seed)
  sample(rep_len(seq_len(K), n))
}

block_penalty_selection <- function(x, y, K = 5, alpha = 0.5,
                                    lambda = exp(seq(log(0.5), log(0.002), length.out = 40)),
                                    fit_fun = fit_path, seed = 1) {
  n <- nrow(x)
  block <- assign_blocks(n, K, seed)
  rows <- split(seq_len(n), block)
  nl <- length(lambda)

  # inner_loss[v, j, ]: path loss on block j when block v is the outer test block.
  # The fit that leaves out blocks v and j gives both inner_loss[v, j, ] (loss on j)
  # and inner_loss[j, v, ] (loss on v), so one glmnet call serves two outer blocks.
  inner_loss <- array(NA_real_, c(K, K, nl))
  for (v in 1:(K - 1)) {
    for (j in (v + 1):K) {
      keep <- which(!(block %in% c(v, j)))
      fit <- fit_fun(x[keep, , drop = FALSE], y[keep], lambda, alpha)
      inner_loss[v, j, ] <- path_mse(fit, x[rows[[j]], , drop = FALSE], y[rows[[j]]])
      inner_loss[j, v, ] <- path_mse(fit, x[rows[[v]], , drop = FALSE], y[rows[[v]]])
    }
  }

  out <- data.frame(block = seq_len(K), lambda_hat = NA_real_, test_mse = NA_real_)
  for (v in seq_len(K)) {
    # average over the K - 1 inner validation blocks, then pick the best lambda
    score <- colMeans(inner_loss[v, -v, ])
    best <- which.min(score)
    keep <- which(block != v)
    fit <- fit_fun(x[keep, , drop = FALSE], y[keep], lambda[best], alpha)
    out$lambda_hat[v] <- lambda[best]
    out$test_mse[v] <- path_mse(fit, x[rows[[v]], , drop = FALSE], y[rows[[v]]])
  }
  out
}
