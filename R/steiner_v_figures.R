## Figures of the V sweep, from results/steiner-v/summary.csv.
##   total:    the excess variance of one run of Steiner over rerandomized nested CV, against V
##   channels: the cross channel against V, and the shared channel against V', Steiner and hybrid
## Run by the rule steiner_v_figures of the Snakefile.
source("R/lib/artefacts.R")
suppressMessages(library(ggplot2))
suppressMessages(library(patchwork))

s <- read.csv(track_read(snakemake@input[["summary"]]))

AIM_LABELS <- c(
    a_full  = "(a) tuned learner: ridge or tree",
    a_ridge = "(a) tuned learner: ridge",
    c_tree  = "(c) MSE of CV: depth-2 tree",
    c_ols   = "(c) MSE of CV: OLS"
)
## the first six slots of the validated categorical palette, one per number of inner folds
VP_COLORS <- c("#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17")
VP_SHAPES <- c(16, 17, 15, 18, 8, 4)

s$aim <- factor(s$aim, levels = names(AIM_LABELS), labels = AIM_LABELS)
vps <- sort(unique(s$Vp))
s$Vp_f <- factor(s$Vp, levels = vps)
names(VP_COLORS) <- NULL
cols <- setNames(VP_COLORS[seq_along(vps)], vps)
shps <- setNames(VP_SHAPES[seq_along(vps)], vps)
v_breaks <- sort(unique(s$V))

base_theme <- theme_minimal(base_size = 9) +
    theme(panel.grid.minor = element_blank(),
          panel.grid.major = element_line(colour = "grey92", linewidth = 0.3),
          strip.text = element_text(hjust = 0, face = "bold"),
          legend.position = "bottom")

## ---- total excess against V
p1 <- ggplot(s, aes(V, st_total, colour = Vp_f, shape = Vp_f, group = Vp_f)) +
    geom_hline(yintercept = 0, colour = "grey50", linewidth = 0.3) +
    geom_line(linewidth = 0.5) +
    geom_errorbar(aes(ymin = st_total - 2 * st_total_se, ymax = st_total + 2 * st_total_se),
                  width = 0.03, linewidth = 0.4) +
    geom_point(size = 2) +
    scale_x_log10(breaks = v_breaks) +
    scale_colour_manual(values = cols, name = "inner folds V'") +
    scale_shape_manual(values = shps, name = "inner folds V'") +
    facet_wrap(~aim, ncol = 2, scales = "free_y") +
    labs(x = "outer folds V (log scale)",
         y = "excess variance of one run (% of rerandomized)") +
    base_theme
save_figure(snakemake@output[["total"]], p1, width = 6.5, height = 5.2)

## ---- channels: cross against V, shared against V'
long <- rbind(
    data.frame(s[, c("V", "m", "Vp", "Vp_f", "aim")], scheme = "Steiner", channel = "cross",
               x = s$V, y = s$st_cross, se = s$st_cross_se),
    data.frame(s[, c("V", "m", "Vp", "Vp_f", "aim")], scheme = "Steiner", channel = "shared",
               x = s$Vp, y = s$st_shared, se = s$st_shared_se),
    data.frame(s[, c("V", "m", "Vp", "Vp_f", "aim")], scheme = "hybrid", channel = "cross",
               x = s$V, y = s$hy_cross, se = s$hy_cross_se),
    data.frame(s[, c("V", "m", "Vp", "Vp_f", "aim")], scheme = "hybrid", channel = "shared",
               x = s$Vp, y = s$hy_shared, se = s$hy_shared_se)
)
## the hybrid scheme is the Steiner scheme when m = 2, so only m > 2 is drawn for it
long <- long[long$scheme == "Steiner" | long$m > 2, ]
long$scheme <- factor(long$scheme, levels = c("Steiner", "hybrid"))
## spread the designs that share an x value, so their intervals do not overlap
long$xd <- long$x * exp(0.06 * (as.numeric(factor(long$V)) - 4) / 4 +
                        ifelse(long$scheme == "hybrid", 0.035, 0))

panel <- function(d, xlab, breaks) {
    ggplot(d, aes(xd, y, colour = Vp_f)) +
        geom_hline(yintercept = 0, colour = "grey50", linewidth = 0.3) +
        geom_errorbar(aes(ymin = y - 2 * se, ymax = y + 2 * se), width = 0, linewidth = 0.4) +
        geom_point(aes(shape = scheme), size = 1.9, stroke = 0.7, fill = "white") +
        scale_x_log10(breaks = breaks) +
        scale_colour_manual(values = cols, name = "inner folds V'") +
        scale_shape_manual(values = c(Steiner = 16, hybrid = 21), name = "scheme") +
        facet_wrap(~aim, nrow = 1, scales = "free_y") +
        labs(x = xlab, y = NULL) +
        base_theme
}
pc <- panel(long[long$channel == "cross", ], "outer folds V (log scale)", v_breaks) +
    labs(y = "cross channel (%)") + theme(legend.position = "none")
ps <- panel(long[long$channel == "shared", ], "inner folds V' (log scale)", vps) +
    labs(y = "shared channel (%)")

save_figure(snakemake@output[["channels"]], patchwork::wrap_plots(pc, ps, ncol = 1, heights = c(0.45, 0.55)),
            width = 8.5, height = 5.4)
