# Figure design brief: car-commute and cardiovascular mortality paper (Journal of Transport & Health)

## Purpose
Redraw the paper's figures so each one states its message at a glance, keeps every number traceable to the
result tables, and shares one visual language across Figures 1-5. The current figures are correct but plain.

## Design principles (apply these; do NOT copy code from any third-party template library)
1. One question per panel; the panel title states the answer in plain words (claim title), not the variable name.
2. Novelty comes from information organisation, not decoration: prefer layering complementary encodings on a
   shared axis (raw points + summary + reference band; line + confidence band + labelled key points) over adding panels.
3. Visual hierarchy: light fill with darker edge of the same hue for areas and bars; background context in grey;
   the one thing the reader must see in the accent colour. At most two accent colours per figure.
4. Direct labelling at line ends or next to points instead of legends wherever space allows.
5. Interval plots: identical line width for every interval; whiskers capped at both ends; a right-hand column
   listing "estimate (95% CI)"; a vertical zero line; the direction of harm written on the plot
   ("<- lower ... | higher ->"); the primary estimate marked (bold label, light grey band).
6. Reference quantities (expected effects, minimum detectable effects, totals) drawn as labelled lines/bands,
   not legend entries.
7. Label economy: no redundant axis titles when the panel title already says it; units always present.
8. Every number shown must be read from the result tables in the repository, never typed from memory.

## Shared palette (hex)
- Age bands (ordered warm->cool): 16-34 #F4A259, 35-44 #E4572E, 45-54 #A23B72, 55-64 #4F518C, 65+ #2C2C54
- Core nine counties #2F4B7C; adjacent six counties #6FA8DC
- Generic-sitting expectation / scenario: blue #1F4E9A; driving-specific expectation / scenario: red #C8402A
- Neutral data: #4D4D4D; background context: #BDBDBD; shaded reference bands: fill colour at alpha 0.12-0.18
- Diverging map scale: purple-orange (PuOr), capped at +/-20 points; sequential map scale: viridis
- Post-2020 period: light grey background band (#F0F0F0) with the note "no 2020 microdata"

## Typography and output
- Font Arial (fallback Helvetica/DejaVu Sans); base size 8.5 pt; panel letters 12 pt bold; titles 9 pt.
- Widths: full page 185 mm, single column 90 mm; 300 dpi PNG plus vector PDF; white background.
- Use R (ggplot2 + patchwork + ggtext, ragg) or Python matplotlib; either is acceptable. Save the script.
- Render, then LOOK at the output (read the PNG) and fix overlaps, clipping and misaligned rows before delivering.

## Data and current figures
Repository (public): https://github.com/McCreeTang/car-commute-cardiovascular-mortality
  results/*.csv (model estimates, burden results, trends), data_derived/*.parquet (panels, tract data),
  figures/Figure_1..5.png and Figure_S1..S3.png (current versions), scripts/national/fig4_source/make_fig4.R
  (the already-redrawn Figure 4, whose style the other figures should match).
Clone it with git (github.com is reachable). The manuscript markdown is supplied as an artifact; its
figure captions state exactly what each panel must show. Do not change what a panel shows without saying so.
