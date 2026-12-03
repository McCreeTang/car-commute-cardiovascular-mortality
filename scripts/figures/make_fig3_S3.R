
## make_fig3_S3.R -- Figure 3 and Figure S3 (association forest plots), own ggplot2 code.
## Style follows the redrawn Figure 4 (capped whiskers, uniform line width, estimate column,
## harm-direction labels, labelled reference lines/bands). Every number is read from
## figure3_S3_plotted_values.csv, which is built from results/panel_models.csv,
## results/tract_models.csv and results/national_benchmarks.csv.
suppressPackageStartupMessages({library(ggplot2); library(dplyr); library(readr); library(patchwork); library(ggtext)})
fam <- "Arial"; red <- "#C8402A"; blue <- "#1F4E9A"; neutral <- "#4D4D4D"; ctx <- "#BDBDBD"
fmt1 <- function(x) sub("-", "\u2212", formatC(x, format = "f", digits = 1))
fmt3 <- function(x) sub("-", "\u2212", formatC(x, format = "f", digits = 3))
ci1 <- function(p, lo, hi) sprintf("%s (%s to %s)", fmt1(p), fmt1(lo), fmt1(hi))
ci3 <- function(p, lo, hi) sprintf("%s (%s to %s)", fmt3(p), fmt3(lo), fmt3(hi))
umin <- function(x) sub("-", "\u2212", x)

base <- theme_classic(base_size = 8.5, base_family = fam) +
  theme(axis.line = element_line(linewidth = 0.4), axis.ticks = element_line(linewidth = 0.4),
        plot.title = element_text(size = 9, face = "plain", hjust = 0, margin = margin(b = 4)),
        plot.title.position = "plot", plot.tag = element_text(size = 12, face = "bold", family = fam))
forest_theme <- base + theme(axis.title.y = element_blank(), axis.line.y = element_blank(), axis.ticks.y = element_blank(),
                             axis.text.y = element_markdown(size = 7.8, colour = "black", hjust = 1),
                             legend.position = "none")
table_theme <- theme_void(base_family = fam) +
  theme(plot.title = element_text(size = 7.8, hjust = 0.5, face = "plain", margin = margin(b = 4)), plot.title.position = "plot")

vals <- read_csv("figure3_S3_plotted_values.csv", show_col_types = FALSE)

## ---------------- panel: county two-way FE mortality models -------------------
make_mortality_panel <- function(tag_title) {
  pa <- vals |> filter(panel == "a", grepl("^M_", row_id)) |>
    mutate(ypos = c(7, 6, 5, 3, 2, 1), primary = primary_or_fdr_sig, txt = ci1(estimate, ci_lo, ci_hi))
  ref <- vals |> filter(panel == "a", grepl("^expected", row_id))
  sit05 <- ref$estimate[ref$row_id == "expected_generic_sitting_f0.5"]
  sit10 <- ref$estimate[ref$row_id == "expected_generic_sitting_f1.0"]
  drv   <- ref$estimate[ref$row_id == "expected_driving_specific"]
  ytop <- 7; ylab <- pa$label; ylab[pa$primary] <- paste0("**", ylab[pa$primary], "**<br><span style='font-size:6.5pt'>(primary outcome)</span>")
  p <- ggplot(pa) +
    annotate("rect", xmin = -Inf, xmax = Inf, ymin = ytop - 0.5, ymax = ytop + 0.5, fill = "grey93") +
    annotate("rect", xmin = 0, xmax = Inf, ymin = -Inf, ymax = Inf, fill = red, alpha = 0.06) +
    geom_rect(aes(xmin = -mde, xmax = mde, ymin = ypos - 0.42, ymax = ypos + 0.42), fill = ctx, alpha = 0.45) +
    annotate("text", x = pa$mde[pa$primary] + 0.4, y = ytop + 0.27, label = "MDE", hjust = 0, size = 2.3, family = fam, colour = "grey35") +
    geom_vline(xintercept = 0, linewidth = 0.5, colour = "grey30") +
    # expected effects, drawn for the primary row only, extended upward as leaders to their labels
    annotate("segment", x = drv, xend = drv, y = ytop - 0.5, yend = ytop + 2.45, colour = red, linewidth = 0.6, linetype = "22") +
    annotate("segment", x = sit05, xend = sit05, y = ytop - 0.5, yend = ytop + 2.45, colour = blue, linewidth = 0.6, linetype = "22") +
    geom_errorbar(aes(y = ypos, xmin = ci_lo, xmax = ci_hi), width = 0.22, linewidth = 0.55, colour = "black", orientation = "y") +
    geom_point(aes(y = ypos, x = estimate), shape = 21, size = 2.5, stroke = 0.7, colour = "black", fill = "black") +
    annotate("label", x = drv + 0.6, y = ytop + 2.85, hjust = 0, size = 2.5, family = fam, colour = red, fill = "white", linewidth = 0, lineheight = 0.95,
             label = sprintf("expected if driving time carried the\ncohort-study risk: +%s%%", fmt1(drv))) +
    annotate("label", x = sit05 - 0.6, y = ytop + 2.85, hjust = 1, size = 2.5, family = fam, colour = blue, fill = "white", linewidth = 0, lineheight = 0.95,
             label = sprintf("expected from the extra sitting alone:\n+%s to +%s%% (at zero on this scale)", formatC(sit05, format = "f", digits = 2), formatC(sit10, format = "f", digits = 2))) +
    annotate("text", x = -0.7, y = ytop + 1.7, label = "\u2190 lower mortality where commutes are longer", hjust = 1, size = 2.6, family = fam, colour = "grey25") +
    annotate("text", x = drv + 0.6, y = ytop + 1.7, label = "higher \u2192", hjust = 0, size = 2.6, family = fam, colour = red) +
    scale_y_continuous(breaks = c(pa$ypos, 7.9, 3.9),
                       labels = c(ylab, "**Ages 35\u201364**<br><span style='font-size:6.5pt'>(most commuters)</span>",
                                  "**Ages 65+**<br><span style='font-size:6.5pt'>(few commuters)</span>"), expand = c(0, 0)) +
    scale_x_continuous(breaks = seq(-20, 20, 10), labels = umin) +
    coord_cartesian(xlim = c(-21, 25), ylim = c(0.45, ytop + 3.5), clip = "off") +
    labs(x = "Difference in county mortality rate (% per 10-point higher share of 60+ minute commutes)", title = tag_title) + forest_theme
  t <- ggplot(pa) + geom_text(aes(x = 0, y = ypos, label = txt), hjust = 0, size = 2.55, family = fam) +
    scale_y_continuous(expand = c(0, 0)) + coord_cartesian(ylim = c(0.45, ytop + 3.5), clip = "off") +
    scale_x_continuous(limits = c(0, 1), expand = c(0, 0)) + labs(title = "% (95% CI)") + table_theme
  list(plot = p, table = t, data = pa)
}

## ---------------- panel: tract spatial models --------------------------------
make_tract_panel <- function(both_periods, tag_title) {
  pb <- vals |> filter(panel == "b")
  if (!both_periods) pb <- pb |> filter(grepl("2015", age_band))
  lev <- c("Coronary heart disease", "Stroke", "High blood pressure", "Diagnosed diabetes", "Obesity", "No leisure-time physical activity")
  pb <- pb |> mutate(yb = 7 - match(label, lev), p1 = grepl("2015", age_band),
                     ypos = if (both_periods) yb + ifelse(p1, 0.18, -0.18) else yb,
                     col = ifelse(p1, "black", "#8C8C8C"), fill = ifelse(primary_or_fdr_sig, col, "white"),
                     txt = ci3(estimate, ci_lo, ci_hi))
  ylab <- lev; ylab[6] <- "No leisure-time<br>physical activity"
  ytop <- 6
  p <- ggplot(pb) +
    annotate("rect", xmin = 0, xmax = Inf, ymin = -Inf, ymax = Inf, fill = red, alpha = 0.06) +
    geom_vline(xintercept = 0, linewidth = 0.5, colour = "grey30") +
    geom_errorbar(aes(y = ypos, xmin = ci_lo, xmax = ci_hi, colour = col, group = age_band), width = 0.22, linewidth = 0.55, orientation = "y") +
    geom_point(aes(y = ypos, x = estimate, fill = fill, colour = col), shape = 21, size = 2.5, stroke = 0.7) +
    scale_colour_identity() + scale_fill_identity() +
    annotate("text", x = -0.012, y = ytop + 0.95, label = "\u2190 lower prevalence where commutes are longer", hjust = 1, size = 2.6, family = fam, colour = "grey25") +
    annotate("text", x = 0.012, y = ytop + 0.95, label = "higher \u2192", hjust = 0, size = 2.6, family = fam, colour = red) +
    scale_y_continuous(breaks = 6:1, labels = ylab, expand = c(0, 0)) +
    scale_x_continuous(breaks = round(seq(-0.6, 0.1, 0.1), 1), labels = function(x) umin(formatC(x, format = "f", digits = 1))) +
    coord_cartesian(xlim = c(-0.6, 0.15), ylim = c(0.4, ytop + 1.3), clip = "off") +
    labs(x = "Difference in modelled prevalence (percentage points per 10-point higher share of 60+ minute commutes)", title = tag_title) + forest_theme
  # in-panel key (no legend glyph list): placed in the empty lower-left region
  kx <- -0.595; ky <- if (both_periods) c(6.45, 6.05, 5.65) else c(6.45, 6.05)
  if (both_periods) {
    p <- p + annotate("point", x = kx, y = ky[1], shape = 21, size = 2.3, fill = "black", colour = "black") +
      annotate("text", x = kx + 0.014, y = ky[1], label = "2015\u20132019 commutes, 2019 health survey", hjust = 0, size = 2.6, family = fam) +
      annotate("point", x = kx, y = ky[2], shape = 21, size = 2.3, fill = "#8C8C8C", colour = "#8C8C8C") +
      annotate("text", x = kx + 0.014, y = ky[2], label = "2020\u20132024 commutes, 2023 health survey", hjust = 0, size = 2.6, family = fam, colour = "#595959") +
      annotate("point", x = kx, y = ky[3], shape = 21, size = 2.3, fill = "white", colour = "black") +
      annotate("text", x = kx + 0.014, y = ky[3], label = "open marker: not significant after FDR control", hjust = 0, size = 2.6, family = fam)
  } else {
    p <- p + annotate("point", x = kx, y = ky[1], shape = 21, size = 2.3, fill = "black") +
      annotate("text", x = kx + 0.014, y = ky[1], label = "significant after FDR control", hjust = 0, size = 2.6, family = fam) +
      annotate("point", x = kx, y = ky[2], shape = 21, size = 2.3, fill = "white") +
      annotate("text", x = kx + 0.014, y = ky[2], label = "not significant", hjust = 0, size = 2.6, family = fam)
  }
  t <- ggplot(pb) + geom_text(aes(x = 0, y = ypos, label = txt, colour = col), hjust = 0, size = 2.55, family = fam) + scale_colour_identity() +
    scale_y_continuous(expand = c(0, 0)) + coord_cartesian(ylim = c(0.4, ytop + 1.3), clip = "off") +
    scale_x_continuous(limits = c(0, 1), expand = c(0, 0)) + labs(title = "percentage points (95% CI)") + table_theme
  list(plot = p, table = t, data = pb)
}

render <- function(fig, stem, h_mm) {
  ragg::agg_png(paste0(stem, ".png"), width = 185, height = h_mm, units = "mm", res = 300, background = "white"); print(fig); invisible(dev.off())
  grDevices::cairo_pdf(paste0(stem, ".pdf"), width = 185/25.4, height = h_mm/25.4, family = fam); print(fig); invisible(dev.off())
}

## ---------------- Figure 3 ---------------------------------------------------
A <- make_mortality_panel("County cardiovascular mortality is not higher where long commutes are more common;\ntwo coronary heart disease rates are lower")
B <- make_tract_panel(FALSE, "Four of six modelled tract outcomes are lower where long commutes are more common;\nnone is significantly higher")
row_a <- (A$plot | A$table) + plot_layout(widths = c(1, 0.27))
row_b <- (B$plot | B$table) + plot_layout(widths = c(1, 0.27))
fig3 <- (row_a / row_b) + plot_layout(heights = c(1.0, 0.72)) +
  plot_annotation(tag_levels = list(c("a", "", "b", ""))) &
  theme(plot.tag = element_text(size = 12, face = "bold", family = fam), plot.margin = margin(4, 4, 4, 4))
render(fig3, "Figure_3", 150)

## ---------------- Figure S3 --------------------------------------------------
SA <- make_tract_panel(TRUE, "No tract outcome is significantly higher where long commutes are more common in either period;\nthe 2015\u20132019 inverse associations are absent in 2020\u20132024")
SB <- make_mortality_panel("County cardiovascular mortality is not higher where long commutes are more common;\ntwo coronary heart disease rates are lower")
row_sa <- (SA$plot | SA$table) + plot_layout(widths = c(1, 0.27))
row_sb <- (SB$plot | SB$table) + plot_layout(widths = c(1, 0.27))
figS3 <- (row_sa / row_sb) + plot_layout(heights = c(1.0, 0.85)) +
  plot_annotation(tag_levels = list(c("a", "", "b", ""))) &
  theme(plot.tag = element_text(size = 12, face = "bold", family = fam), plot.margin = margin(4, 4, 4, 4))
render(figS3, "Figure_S3", 185)

## print what was plotted
cat("Figure 3a / S3b rows:\n"); print(as.data.frame(A$data[, c("label", "age_band", "estimate", "ci_lo", "ci_hi", "mde")]), digits = 4)
cat("Figure 3b rows:\n"); print(as.data.frame(B$data[, c("label", "estimate", "ci_lo", "ci_hi", "primary_or_fdr_sig")]), digits = 4)
cat("done\n")
