library(glmnet)

ridge_fit <- function(x, y, lambda) glmnet(x, y, alpha = 0, lambda = lambda)

crossfit_aipw_ridge <- function(x, a, y, fold_id, lambdas = c(0.01, 0.1, 1),
                                fit_fun = ridge_fit) {
  K <- max(fold_id)
  w <- cbind(x, a = a)
  cache <- new.env()
  psi <- numeric(length(y))
  chosen <- numeric(K)
  for (v in seq_len(K)) {
    tr <- which(fold_id != v)
    te <- which(fold_id == v)
    risk <- setNames(numeric(length(lambdas)), lambdas)
    for (j in setdiff(seq_len(K), v)) {
      fit_rows <- tr[fold_id[tr] != j]
      val_rows <- tr[fold_id[tr] == j]
      for (lam in lambdas) {
        key <- paste(v, j, lam)
        if (is.null(cache[[key]])) {
          cache[[key]] <- fit_fun(w[fit_rows, ], y[fit_rows], lam)
        }
        pr <- as.numeric(predict(cache[[key]], w[val_rows, ]))
        risk[as.character(lam)] <- risk[as.character(lam)] + sum((y[val_rows] - pr)^2)
      }
    }
    lam_star <- lambdas[which.min(risk)]
    chosen[v] <- lam_star
    fit <- fit_fun(w[tr, ], y[tr], lam_star)
    mu1 <- as.numeric(predict(fit, cbind(x[te, ], a = 1)))
    mu0 <- as.numeric(predict(fit, cbind(x[te, ], a = 0)))
    ps <- glm(a[tr] ~ x[tr, ], family = binomial())
    e <- plogis(cbind(1, x[te, ]) %*% coef(ps))
    psi[te] <- mu1 - mu0 + a[te] * (y[te] - mu1) / e - (1 - a[te]) * (y[te] - mu0) / (1 - e)
  }
  list(estimate = mean(psi), se = sd(psi) / sqrt(length(psi)), lambda = chosen)
}

set.seed(77)
reg <- read.csv("data/processed/registry_cohort.csv")
xm <- as.matrix(reg[, grep("^cov", names(reg))])
fold_id <- sample(rep(1:5, length.out = nrow(reg)))
out <- crossfit_aipw_ridge(xm, reg$treated, reg$outcome, fold_id)
print(out)
