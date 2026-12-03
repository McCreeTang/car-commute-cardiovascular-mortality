# Figure S2: mean one-way commute of commuters by age band, 14 counties, 2010-2024.
# Input: figS2_source/s2.csv = rows county_fips == "ALL14" of data_derived/pums_county_year_age.parquet
# (columns year, age_band, mean_commute_min, mean_commute_min_se). Run from this folder.
suppressPackageStartupMessages({library(ggplot2); library(dplyr); library(readr)})
d <- read_csv("figS2_source/s2.csv", show_col_types = FALSE) |>
  mutate(age_band = factor(age_band, levels = c("16\u201334","35\u201344","45\u201354","55\u201364","65+")),
         seg = ifelse(year <= 2019, "pre", "post"), lo = mean_commute_min - 1.96*mean_commute_min_se, hi = mean_commute_min + 1.96*mean_commute_min_se)
pal <- c("16\u201334"="#F4A259","35\u201344"="#E4572E","45\u201354"="#A23B72","55\u201364"="#4F518C","65+"="#2C2C54")
lab <- d |> filter(year == 2024) |> mutate(y = mean_commute_min)
lab$y[lab$age_band=="16\u201334"] <- lab$y[lab$age_band=="16\u201334"] + 0.25; lab$y[lab$age_band=="65+"] <- lab$y[lab$age_band=="65+"] - 0.25
pk <- d |> filter(year == 2019)
p <- ggplot(d, aes(year, mean_commute_min, colour = age_band, fill = age_band, group = interaction(age_band, seg))) +
  annotate("rect", xmin = 2020, xmax = 2024.9, ymin = -Inf, ymax = Inf, fill = "#F0F0F0") +
  annotate("text", x = 2022.45, y = 25.3, label = "no 2020 microdata;\ncommuters differently\nselected after 2020", size = 2.5, colour = "grey35", family = "Arial", lineheight = 0.95) +
  geom_ribbon(aes(ymin = lo, ymax = hi), alpha = 0.15, colour = NA) +
  geom_line(linewidth = 0.8) + geom_point(size = 1.6, shape = 21, fill = "white", stroke = 0.8) +
  geom_text(data = pk, aes(label = sprintf("%.1f", mean_commute_min)), nudge_y = 0.45, size = 2.4, family = "Arial", show.legend = FALSE) +
  geom_text(data = lab, aes(x = 2024.25, y = y, label = age_band), hjust = 0, size = 2.8, family = "Arial", fontface = "bold") +
  scale_colour_manual(values = pal) + scale_fill_manual(values = pal) +
  scale_x_continuous(breaks = c(2010, 2013, 2016, 2019, 2021, 2024), limits = c(2009.6, 2025.9)) + scale_y_continuous(breaks = seq(24, 36, 2)) +
  labs(x = "Survey year", y = "Mean one-way commute of commuters (minutes)",
       title = "Commutes lengthened in every age band to 2019, most for ages 35\u201354,\nthen fell after 2020 and had partly recovered by 2024",
       caption = "Shaded ribbons: 95% confidence intervals from 80 replicate weights. Labels at 2019 give the peak value.") +
  theme_classic(base_size = 8.5, base_family = "Arial") +
  theme(legend.position = "none", plot.title = element_text(size = 9, hjust = 0), plot.title.position = "plot",
        plot.caption = element_text(size = 7, hjust = 0, colour = "grey30"), plot.caption.position = "plot", axis.line = element_line(linewidth = 0.4))
ragg::agg_png("Figure_S2.png", width = 140, height = 95, units = "mm", res = 300, background = "white"); print(p); invisible(dev.off())
cairo_pdf("Figure_S2.pdf", width = 140/25.4, height = 95/25.4, family = "Arial"); print(p); invisible(dev.off())
