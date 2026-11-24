source("R/crossfit_mar_mean.R")

set.seed(11)
survey <- read.csv("data/processed/followup_survey.csv")
covars <- c("age", "bmi", "baseline_score", "income")
K <- 5
fold_id <- sample(rep(seq_len(K), length.out = nrow(survey)))
out <- crossfit_mar_mean(survey[, covars], survey$score_12m, as.integer(!is.na(survey$score_12m)),
                         fold_id)
print(out)
