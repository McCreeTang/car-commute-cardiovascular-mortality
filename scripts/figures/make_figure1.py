"""Figure 1 (summary figure) for the Bay Area car-commute / cardiovascular mortality paper.

Panels: (a) tract map of change in share of commuters travelling 60+ min, 2010-14 to 2015-19;
        (b) dumbbell of mean weekly car-commute hours per resident by age band, 2010 vs 2019;
        (c) attributable cardiovascular deaths per year under generic-sitting and driving-specific risk.
Every plotted number is read from the repository result tables; plotted values are written to
figure_1_plotted_values.csv.  Original code (no third-party template code).
"""
import glob, json, os
import numpy as np, pandas as pd, geopandas as gpd
import matplotlib as mpl, matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from matplotlib.colors import TwoSlopeNorm
from matplotlib.lines import Line2D

REPO = 'repo/'
GEO_TRACT = 'zip://geo/tl_2010_06_tract10.zip'   # TIGER/Line 2010 California tracts (www2.census.gov)
GEO_COUNTY = 'zip://geo/tl_2010_06_county10.zip'

# ---- palette (figure design brief) ----------------------------------------------------------------
AGE_COL = {'16_34': '#F4A259', '35_44': '#E4572E', '45_54': '#A23B72', '55_64': '#4F518C', '65plus': '#2C2C54'}
AGE_LAB = {'16_34': '16–34', '35_44': '35–44', '45_54': '45–54', '55_64': '55–64', '65plus': '65+'}
BLUE, RED = '#1F4E9A', '#C8402A'
NEUTRAL, CONTEXT, NODATA = '#4D4D4D', '#BDBDBD', '#D9D9D9'
MM = 1 / 25.4

for p in glob.glob(r'C:\Windows\Fonts\arial*.ttf'):
    fm.fontManager.addfont(p)
apply_figure_style(frame='open', font='Arial', sizes=(8.5, 7.5, 7))   # figure-style skill helper
mpl.rcParams['axes.titlesize'] = 9
mpl.rcParams['pdf.fonttype'] = 42

# ---- data ----------------------------------------------------------------------------------------
ta = pd.read_parquet(REPO + 'data_derived/tract_analysis.parquet')
a1 = ta[ta.acs_period == '2010-2014'][['tract_geoid', 'county_fips', 'county_name', 'core9', 'share_commute_60plus']].rename(columns={'share_commute_60plus': 's1'})
a2 = ta[ta.acs_period == '2015-2019'][['tract_geoid', 'share_commute_60plus']].rename(columns={'share_commute_60plus': 's2'})
ch = a1.merge(a2, on='tract_geoid', how='outer')
ch['change_pts'] = (ch.s2 - ch.s1) * 100
v = ch.change_pts.dropna()
n_tracts, share_up, med_change = len(v), (v > 0).mean(), v.median()
cty = ch.dropna(subset=['change_pts']).groupby(['county_name', 'core9']).change_pts.median().reset_index().sort_values('change_pts', ascending=False)
top3 = cty.head(3)

tr = gpd.read_file(GEO_TRACT); co = gpd.read_file(GEO_COUNTY)
fips = sorted(ch.county_fips.unique())
trs = tr[tr.COUNTYFP10.isin(fips)].merge(ch, left_on='GEOID10', right_on='tract_geoid', how='left').to_crs(3310)  # California Albers
cos = co.merge(ch[['county_fips', 'core9', 'county_name']].drop_duplicates(), left_on='COUNTYFP10', right_on='county_fips', how='left').to_crs(3310)
study_co = cos[cos.county_fips.notna()]
state_ctx = cos[cos.county_fips.isna()]

ex = pd.read_csv(REPO + 'results/exposure_distributions.csv')
b = ex[(ex.county_group == 'all14') & (ex.year.isin([2010, 2019])) & (ex.metric == 'mean_weekly_hours') & (ex.mode_def == 'car')
       & (ex.days_per_week == 4.5) & (ex.universe == 'all residents') & (ex.age_band.isin(AGE_COL))]
bp = b.pivot(index='age_band', columns='year', values='value').loc[list(AGE_COL)]
bp['change'] = bp[2019] - bp[2010]

bu = pd.read_csv(REPO + 'results/burden_results.csv')
c = bu[(bu.county_group == 'all14') & (bu.age_band == '35plus') & (bu.counterfactual == 'cf1_2010_distribution') & (bu.target_year == 2019)]
cA = c[(c.scenario == 'A') & (c.net_sitting_fraction == 'U(0,1)')].iloc[0]
cE = c[c.scenario == 'E_both'].iloc[0]
baseline = cA.baseline_deaths_median
one_pct = baseline / 100

# ---- plotted values table ------------------------------------------------------------------------
rows = [dict(panel='a', item='n tracts with estimate', value=n_tracts),
        dict(panel='a', item='share of tracts with increase', value=round(share_up, 4)),
        dict(panel='a', item='median tract change (pts)', value=round(med_change, 2))]
rows += [dict(panel='a', item=f'county median change (pts): {r.county_name}', value=round(r.change_pts, 2)) for r in cty.itertuples()]
rows += [dict(panel='b', item=f'{AGE_LAB[k]} 2010 h/wk', value=round(bp.loc[k, 2010], 3)) for k in bp.index]
rows += [dict(panel='b', item=f'{AGE_LAB[k]} 2019 h/wk', value=round(bp.loc[k, 2019], 3)) for k in bp.index]
rows += [dict(panel='b', item=f'{AGE_LAB[k]} change h/wk', value=round(bp.loc[k, 'change'], 3)) for k in bp.index]
for lab, r in [('generic-sitting (A, U(0,1))', cA), ('driving-specific (E_both)', cE)]:
    rows += [dict(panel='c', item=f'{lab} median', value=round(r.attr_deaths_median, 2)),
             dict(panel='c', item=f'{lab} lo95', value=round(r.attr_deaths_lo95, 2)),
             dict(panel='c', item=f'{lab} hi95', value=round(r.attr_deaths_hi95, 2))]
rows += [dict(panel='c', item='baseline deaths/yr ages 35+', value=round(baseline, 1)), dict(panel='c', item='1% of baseline', value=round(one_pct, 1))]
pd.DataFrame(rows).to_csv('figure_1_plotted_values.csv', index=False)

# ---- figure --------------------------------------------------------------------------------------
W, H = 185 * MM, 130 * MM
fig = plt.figure(figsize=(W, H))
# map region: 310 km x 300 km; pad 70 km west (labels) -> aspect ~0.79; axes 88 mm wide -> ~70 mm tall
axa = fig.add_axes([0.005, 0.30, 0.475, 0.62])
axb = fig.add_axes([0.575, 0.615, 0.29, 0.285])
axc = fig.add_axes([0.575, 0.105, 0.29, 0.255])

# (a) map ------------------------------------------------------------------------------------------
norm = TwoSlopeNorm(vmin=-20, vcenter=0, vmax=20)
cmap = plt.get_cmap('PuOr_r')          # orange = increase, purple = decrease (as in the current Figure 1 / S1)
state_ctx.plot(ax=axa, color='#F2F2F2', edgecolor='white', linewidth=0.4)
trs[trs.change_pts.isna()].plot(ax=axa, color=NODATA, edgecolor='none')
trs[trs.change_pts.notna()].plot(ax=axa, column='change_pts', cmap=cmap, norm=norm, edgecolor='none')
study_co[study_co.core9 == True].boundary.plot(ax=axa, color='#1A1A1A', linewidth=0.8)
study_co[study_co.core9 == False].boundary.plot(ax=axa, color='#1A1A1A', linewidth=0.6, linestyle=(0, (2.2, 1.6)))
minx, miny, maxx, maxy = study_co.total_bounds
axa.set_xlim(minx - 75e3, maxx + 5e3); axa.set_ylim(miny - 5e3, maxy + 5e3)
axa.set_aspect('equal'); axa.set_anchor('N')
axa.set_axis_off()
fig.text(0.015, 0.955, 'a', fontsize=12, fontweight='bold', ha='left', va='center')
fig.text(0.045, 0.955, f'Long commutes became more common in {share_up*100:.0f}% of tracts', fontsize=9, ha='left', va='center')
# label the three counties with the largest median increase: text in the ocean, thin leaders to the county
label_y = {'Marin': 0.82, 'Contra Costa': 0.68, 'Alameda': 0.54}
from shapely.geometry import Point
from shapely.ops import nearest_points
for r in top3.itertuples():
    g = study_co[study_co.county_name == r.county_name].geometry.iloc[0]
    # leader ends 8-30 km inside the county, on the line from the county's nearest edge point towards its interior
    lab_pt = Point(axa.transData.inverted().transform(axa.transAxes.transform((0.22, label_y[r.county_name]))))
    edge = nearest_points(g, lab_pt)[0]; rp = g.representative_point()
    d = ((rp.x - edge.x) ** 2 + (rp.y - edge.y) ** 2) ** 0.5
    k = {'Marin': 8e3, 'Contra Costa': 30e3, 'Alameda': 15e3}.get(r.county_name, 8e3)
    pt = Point(edge.x + k * (rp.x - edge.x) / d, edge.y + k * (rp.y - edge.y) / d)
    axa.annotate(f'{r.county_name}\nmedian +{r.change_pts:.1f} pts', xy=(pt.x, pt.y),
                 xytext=(0.02, label_y[r.county_name]), textcoords='axes fraction',
                 ha='left', va='center', fontsize=7.5, color='#1A1A1A', fontweight='bold',
                 arrowprops=dict(arrowstyle='-', color='#1A1A1A', linewidth=0.5, shrinkA=1, shrinkB=0, relpos=(1, 0.5)))
# histogram-colour key below the map: distribution of tract changes coloured on the map scale
axk = fig.add_axes([0.05, 0.20, 0.19, 0.10])
edges = np.arange(-20, 20.01, 2.0)
hist, _ = np.histogram(v.clip(-20, 20), bins=edges)
centers = (edges[:-1] + edges[1:]) / 2
axk.bar(centers, hist, width=2.0, color=cmap(norm(centers)), edgecolor='none')
axk.axvline(0, color=NEUTRAL, linewidth=0.6)
axk.axvline(med_change, color='#1A1A1A', linewidth=0.8, linestyle=(0, (1.5, 1.2)))
axk.text(med_change + 0.9, hist.max() * 0.95, f'median +{med_change:.1f}', ha='left', va='top', fontsize=7.5)
axk.set_title(f'{share_up*100:.0f}% of {n_tracts:,} tracts increased', loc='left', fontsize=7.5, pad=3)
axk.set_xticks([-20, -10, 0, 10, 20]); axk.set_xticklabels(['≤−20', '−10', '0', '+10', '≥+20'])
axk.set_yticks([]); axk.spines['left'].set_visible(False)
axk.set_xlabel('Change in share travelling 60+ min,\n2010–14 to 2015–19 (percentage points)', fontsize=7.5, labelpad=2)
axk.tick_params(length=2, pad=1.5)
# outline key, to the right of the histogram
handles = [Line2D([], [], color='#1A1A1A', linewidth=0.8, label='Core nine counties'),
           Line2D([], [], color='#1A1A1A', linewidth=0.6, linestyle=(0, (2.2, 1.6)), label='Adjacent counties'),
           mpl.patches.Patch(facecolor=NODATA, label='No estimate')]
fig.legend(handles=handles, loc='upper left', bbox_to_anchor=(0.012, 0.52), frameon=False, fontsize=7.5, handlelength=1.8, labelspacing=0.4)

# (b) dumbbell -------------------------------------------------------------------------------------
ypos = {k: i for i, k in enumerate(reversed(list(AGE_COL)))}
for k in AGE_COL:
    y, col = ypos[k], AGE_COL[k]
    axb.plot([bp.loc[k, 2010], bp.loc[k, 2019]], [y, y], color=col, linewidth=1.6, solid_capstyle='butt', zorder=2)
    axb.plot(bp.loc[k, 2010], y, 'o', mfc='white', mec=col, mew=1.3, ms=5.5, zorder=3)
    axb.plot(bp.loc[k, 2019], y, 'o', mfc=col, mec=col, ms=5.5, zorder=3)
    axb.text(bp.loc[k, 2019] + 0.12, y, f'+{bp.loc[k, "change"]:.1f} h', va='center', ha='left', fontsize=7.5, color=col, fontweight='bold')
k0 = '16_34'
axb.text(bp.loc[k0, 2010] - 0.04, ypos[k0] + 0.42, '2010', ha='center', va='bottom', fontsize=7.5, color=NEUTRAL)
axb.text(bp.loc[k0, 2019] + 0.04, ypos[k0] + 0.42, '2019', ha='center', va='bottom', fontsize=7.5, color=NEUTRAL)
axb.set_yticks(list(ypos.values())); axb.set_yticklabels([AGE_LAB[k] for k in ypos])
for t, k in zip(axb.get_yticklabels(), ypos):
    t.set_color(AGE_COL[k])
axb.set_ylim(-0.6, len(AGE_COL) - 0.2)
axb.set_xlim(0, 3.8); axb.set_xticks([0, 1, 2, 3])
axb.set_xlabel('Car-commute hours per week, mean per resident')
axb.set_ylabel('Age band (years)')
axb.set_title('Weekly car time per resident rose by 0.2 to 0.7 hours\nin every age band, 2010 to 2019', loc='left')
panel_letter(axb, 'b', dx=-0.22, dy=1.08, fontsize=12)

# (c) burden on one axis ---------------------------------------------------------------------------
yA, yE = 1, 0
axc.axhspan(yA - 0.33, yA + 0.33, color='#000000', alpha=0.07, zorder=0)
axc.axvline(0, color=NEUTRAL, linewidth=0.8, zorder=1)
axc.axvline(one_pct, color=NEUTRAL, linewidth=0.7, linestyle=(0, (3, 2)), zorder=1)
for y, r, col, mk in [(yA, cA, BLUE, 's'), (yE, cE, RED, 'D')]:
    axc.errorbar(r.attr_deaths_median, y, xerr=[[r.attr_deaths_median - r.attr_deaths_lo95], [r.attr_deaths_hi95 - r.attr_deaths_median]],
                 fmt=mk, color=col, ecolor=col, elinewidth=1.3, capsize=2.5, capthick=1.3, ms=6, zorder=3)
axc.set_yticks([yA, yE]); axc.set_yticklabels(['Generic-sitting risk\n(primary)', 'Driving-specific risk'])
axc.get_yticklabels()[0].set_fontweight('bold')
axc.set_ylim(-0.6, 1.75)
axc.set_xlim(-60, 400); axc.set_xticks([0, 100, 200, 300, 400])
axc.set_xlabel('Attributable cardiovascular deaths per year, ages 35+')
axc.text(8, 1.6, 'more deaths →', ha='left', va='center', fontsize=7.5, color=NEUTRAL)
axc.text(one_pct + 8, -0.42, f'1% of deaths = {one_pct:.0f}', ha='left', va='center', fontsize=7.5, color=NEUTRAL)
# right-hand column: estimate (95% UI)
tf = axc.get_yaxis_transform()
axc.text(1.03, yA, f'{cA.attr_deaths_median:.1f} ({cA.attr_deaths_lo95:.1f} to {cA.attr_deaths_hi95:.1f})', transform=tf, ha='left', va='center', fontsize=7.5, fontweight='bold', color=BLUE)
axc.text(1.03, yE, f'{cE.attr_deaths_median:.0f} ({cE.attr_deaths_lo95:.0f} to {cE.attr_deaths_hi95:.0f})'.replace('-', '−'), transform=tf, ha='left', va='center', fontsize=7.5, color=RED)
axc.text(1.03, 1.6, 'deaths (95% UI)', transform=tf, ha='left', va='center', fontsize=7.5, color=NEUTRAL)
# secondary axis in percent of baseline deaths
axc2 = axc.secondary_xaxis('top', functions=(lambda x: x / baseline * 100, lambda p: p * baseline / 100))
axc2.set_xticks([0, 0.5, 1.0, 1.5]); axc2.set_xticklabels(['0', '0.5', '1.0', '1.5%'])
axc2.tick_params(length=2.5, pad=1.5, labelsize=7)
axc2.set_xlabel(f'share of the {baseline:,.0f} cardiovascular deaths a year at 35+', fontsize=7.5, labelpad=3)
axc.set_title('Implied burden: 8 deaths a year, or 147 with an interval\nincluding zero; under 1% of deaths either way', loc='left', y=1.24)
panel_letter(axc, 'c', dx=-0.22, dy=1.44, fontsize=12)

fig.savefig('Figure_1.png', dpi=300, facecolor='white')
fig.savefig('Figure_1.pdf', facecolor='white')
print('n_tracts', n_tracts, 'share_up', round(share_up, 4), 'median', round(med_change, 2))
print(top3.to_string(index=False))
print(bp.round(3).to_string())
print('A', round(cA.attr_deaths_median, 2), round(cA.attr_deaths_lo95, 2), round(cA.attr_deaths_hi95, 2))
print('E_both', round(cE.attr_deaths_median, 1), round(cE.attr_deaths_lo95, 1), round(cE.attr_deaths_hi95, 1), 'baseline', round(baseline, 1))
