
"""Figure 2 - housing and commuting trends, Bay Area study counties.
Own matplotlib code; every plotted value is read from the repository files.
Run from the directory containing repo/ (git clone of car-commute-cardiovascular-mortality)."""
import numpy as np, pandas as pd, matplotlib as mpl, matplotlib.pyplot as plt
import statsmodels.api as sm
from matplotlib.lines import Line2D

REPO = 'repo'
OUT = 'fig2'
# ---------------------------------------------------------------- palette (design brief)
AGE_COL = {'16_34':'#F4A259','35_44':'#E4572E','45_54':'#A23B72','55_64':'#4F518C','65plus':'#2C2C54'}
AGE_LAB = {'16_34':'16–34','35_44':'35–44','45_54':'45–54','55_64':'55–64','65plus':'65+'}
CORE, ADJ = '#2F4B7C', '#6FA8DC'
NEUTRAL, CONTEXT, BAND = '#4D4D4D', '#BDBDBD', '#F0F0F0'
MM = 1/25.4

# ---------------------------------------------------------------- data
cy = pd.read_parquet(f'{REPO}/data_derived/county_year_panel.parquet')
pa = pd.read_parquet(f'{REPO}/data_derived/pums_county_year_age.parquet')
ld = pd.read_csv(f'{REPO}/data_derived/county_long_difference_2010_2019.csv')

# (a) ZHVI: unweighted mean of county annual means
z = (cy.dropna(subset=['zhvi_mean']).groupby(['core9','year'])
       .agg(zhvi=('zhvi_mean','mean'), n=('zhvi_mean','size'), months=('zhvi_n_months','min')).reset_index())
za = z.pivot(index='year', columns='core9', values='zhvi'); za.columns = ['adjacent','core']
za = za/1000.0
w = cy[cy.year.isin([2010,2019])].pivot(index=['county_fips','core9'], columns='year', values='zhvi_mean').dropna()
w['g'] = (w[2019]/w[2010]-1)*100
growth = w.groupby(level='core9').g.mean()           # mean county-level % increase

# (b),(d) 14-county PUMS totals
a14 = pa[(pa.is_region_total) & (pa.county_fips=='ALL14')]
ages = list(AGE_COL)
b = a14[a14.age_band.isin(ages)].pivot(index='year', columns='age_band', values='share_commute_60plus')[ages]*100
tot = a14[a14.age_band=='16plus'].set_index('year').sort_index()
wfh = tot.share_wfh_workers*100

# (c) least squares, 14 counties
m = sm.OLS(ld.ds60, sm.add_constant(ld.dz)).fit()
slope10 = m.params['dz']*10; ci10 = m.conf_int().loc['dz']*10; p = m.pvalues['dz']
xx = np.linspace(ld.dz.min()-4, ld.dz.max()+4, 100)
pred = m.get_prediction(sm.add_constant(xx)).summary_frame(alpha=0.05)

# ---------------------------------------------------------------- plotted values -> CSV
rows = []
for yr, r in za.iterrows():
    rows += [dict(panel='a', series='core nine counties', x=yr, y=round(r.core,3), unit='ZHVI, thousand US$ (nominal)'),
             dict(panel='a', series='adjacent six counties', x=yr, y=round(r.adjacent,3), unit='ZHVI, thousand US$ (nominal)')]
rows += [dict(panel='a', series=f'mean county growth 2010-2019, {"core" if k else "adjacent"}', x='2010-2019', y=round(v,2), unit='%') for k,v in growth.items()]
for yr, r in b.iterrows():
    for a_ in ages: rows.append(dict(panel='b', series=AGE_LAB[a_], x=yr, y=round(r[a_],3), unit='% of commuters at 60+ min'))
for _, r in ld.iterrows():
    rows.append(dict(panel='c', series=r['name']+(' (core)' if r.core9 else ' (adjacent)'), x=round(r.dz,3), y=round(r.ds60,3), unit='x: home-value growth 2010-2019 %, y: change in 60+ share, points'))
rows.append(dict(panel='c', series='least-squares slope per 10 pp growth', x='', y=round(slope10,3), unit=f'points; 95% CI {ci10.iloc[0]:.3f} to {ci10.iloc[1]:.3f}; p={p:.3f}'))
for yr, v in wfh.items(): rows.append(dict(panel='d', series='workers 16+ working from home', x=yr, y=round(v,3), unit='% of workers'))
pd.DataFrame(rows).to_csv(f'{OUT}/Figure_2_plotted_values.csv', index=False)

# ---------------------------------------------------------------- style
apply_figure_style(font='Arial', sizes=(8.5, 7.5, 7.5))
mpl.rcParams['axes.titlesize'] = 9
TITLE = dict(loc='left', fontsize=9, pad=6)

def repel_1d(ys, min_gap):
    """shift label y positions apart (order preserved) so neighbours are >= min_gap apart"""
    order = np.argsort(ys); y = np.array(ys, float)[order]
    for _ in range(200):
        moved = False
        for i in range(1, len(y)):
            d = y[i]-y[i-1]
            if d < min_gap:
                s = (min_gap-d)/2; y[i-1] -= s; y[i] += s; moved = True
        if not moved: break
    out = np.empty_like(y); out[order] = y; return out

fig = plt.figure(figsize=(185*MM, 150*MM))
gs = fig.add_gridspec(2, 2, left=0.092, right=0.985, top=0.92, bottom=0.085, wspace=0.30, hspace=0.42,
                      width_ratios=[1, 1])
ax_a = fig.add_subplot(gs[0,0]); ax_c = fig.add_subplot(gs[1,0])
ax_b = fig.add_subplot(gs[0,1]); ax_d = fig.add_subplot(gs[1,1], sharex=ax_b)

# ================================================================ (a) home values
ax = ax_a
ax.axvspan(2020, 2026.9, color=BAND, zorder=0, lw=0)
ax.text(2020.25, 1290, 'post-2020', fontsize=7.5, color=NEUTRAL, ha='left', va='top')
for col, c, lab in [('core', CORE, 'Core nine\ncounties'), ('adjacent', ADJ, 'Adjacent six\ncounties')]:
    s = za[col]; yrs = s.index.values
    full = yrs <= 2025
    ax.plot(yrs[full], s.values[full], '-', color=c, lw=1.4, zorder=3)
    ax.plot(yrs[full], s.values[full], 'o', color=c, ms=3.2, zorder=4)
    ax.plot([2025, 2026], [s[2025], s[2026]], '--', color=c, lw=1.0, zorder=3)
    ax.plot(2026, s[2026], 'o', mfc='white', mec=c, ms=3.4, mew=1.1, zorder=4)
    ax.text(2026.45, s[2026], lab, color=c, fontsize=7.5, ha='left', va='center', linespacing=1.0)
# growth annotations at 2019 (mean county-level increase 2010-2019)
ax.annotate(f'+{growth[True]:.0f}% 2010–2019', xy=(2019, za.core[2019]), xytext=(2014.3, za.core[2019]+150),
            fontsize=7.5, color=CORE, ha='left', va='center',
            arrowprops=dict(arrowstyle='-', color=CORE, lw=0.6, shrinkA=0, shrinkB=2))
ax.annotate(f'+{growth[False]:.0f}% 2010–2019', xy=(2019, za.adjacent[2019]), xytext=(2017.6, za.adjacent[2019]-170),
            fontsize=7.5, color=ADJ, ha='center', va='center',
            arrowprops=dict(arrowstyle='-', color=ADJ, lw=0.6, shrinkA=0, shrinkB=2))
ax.text(2026, za.adjacent[2026]-105, 'open:\nJan–Sep\n2026', fontsize=7.5, color=NEUTRAL, ha='center', va='top', linespacing=1.0)
ax.set_xlim(2009.4, 2029.6); ax.set_ylim(0, 1330)
ax.set_xticks([2010, 2014, 2018, 2022, 2026]); ax.set_yticks([0, 400, 800, 1200])
ax.set_ylabel('Zillow home value index\n(thousand US$, nominal)')
ax.set_title('Home values roughly doubled, 2010–2019,\nand have changed little since 2022', **TITLE)

# ================================================================ (b) 60+ share by age
ax = ax_b
ax.axvspan(2020, 2024.9, color=BAND, zorder=0, lw=0)
for a_ in ages:
    s = b[a_]; c = AGE_COL[a_]
    pre = s[s.index <= 2019]; post = s[s.index >= 2021]
    for seg in (pre, post):
        ax.plot(seg.index, seg.values, '-', color=c, lw=1.3, zorder=3)
        ax.plot(seg.index, seg.values, 'o', color=c, ms=2.6, zorder=4)
ends = b.loc[2024, ages].values
ly = repel_1d(ends, 0.78)
for a_, y0, y1 in zip(ages, ends, ly):
    c = AGE_COL[a_]
    ax.plot([2024.12, 2024.55], [y0, y1], '-', color=c, lw=0.5, zorder=3)
    ax.text(2024.65, y1, AGE_LAB[a_], color=c, fontsize=7.5, ha='left', va='center')
# change 2010-2019 annotations for the two highest age bands (headline numbers)
ch = b.loc[2019]-b.loc[2010]
ax.set_xlim(2009.4, 2026.2); ax.set_ylim(7.5, 20.5)
ax.set_yticks([8, 12, 16, 20])
ax.set_ylabel('Commuters travelling\n60+ minutes (%)')
ax.set_title(f'Long commutes rose most at ages 35–54\n(+{ch["35_44"]:.1f} and +{ch["45_54"]:.1f} points, 2010–2019)', **TITLE)
ax.set_xticks([2010, 2013, 2016, 2019, 2021, 2024]); ax.tick_params(axis='x', labelbottom=True)
ax.tick_params(axis='x', length=3)

# ================================================================ (d) work from home
ax = ax_d
ax.axvspan(2020, 2024.9, color=BAND, zorder=0, lw=0)
pre = wfh[wfh.index <= 2019]; post = wfh[wfh.index >= 2021]
for seg in (pre, post):
    ax.plot(seg.index, seg.values, '-', color=NEUTRAL, lw=1.4, zorder=3)
    ax.plot(seg.index, seg.values, 'o', color=NEUTRAL, ms=2.8, zorder=4)
for yr, dx, dy, ha in [(2019, 0, 2.4, 'center'), (2021, -0.25, 1.9, 'center'), (2024, 0.35, 1.0, 'left')]:
    ax.text(yr+dx, wfh[yr]+dy, f'{wfh[yr]:.1f}%', fontsize=7.5, color=NEUTRAL, ha=ha, va='bottom')
ax.text(2020.3, 7.2, 'no 2020 microdata;\ncommuters differently\nselected after 2020', fontsize=7.5, color=NEUTRAL,
        ha='left', va='bottom', linespacing=1.05)
ax.set_ylim(0, 33); ax.set_yticks([0, 10, 20, 30])
ax.set_xticks([2010, 2013, 2016, 2019, 2021, 2024])
ax.set_xlabel('Survey year')
ax.set_ylabel('Workers aged 16+\nworking from home (%)')
ax.set_title(f'Working from home jumped to {wfh[2021]:.0f}% in 2021\nand had fallen back to {wfh[2024]:.0f}% by 2024', **TITLE)

# ================================================================ (c) county scatter
ax = ax_c
ax.axhline(0, color=CONTEXT, lw=0.8, zorder=1)
ax.fill_between(xx, pred['mean_ci_lower'], pred['mean_ci_upper'], color=NEUTRAL, alpha=0.12, lw=0, zorder=1)
ax.plot(xx, pred['mean'], '-', color=NEUTRAL, lw=1.2, zorder=2)
core = ld[ld.core9]; adj = ld[~ld.core9]
ax.scatter(core.dz, core.ds60, s=30, facecolor=CORE, edgecolor=CORE, lw=0.8, zorder=4)
ax.scatter(adj.dz, adj.ds60, s=30, facecolor='white', edgecolor=ADJ, lw=1.2, zorder=4)
# county labels: hand-placed offsets (data units), checked by the bbox QA loop
OFF = {'Alameda':(2.0,0.0,'left'), 'Contra Costa':(2.0,0.0,'left'), 'Marin':(2.0,0.0,'left'), 'Merced':(2.0,0.0,'left'),
       'Napa':(-2.0,0.0,'right'), 'Sacramento':(2.0,0.0,'left'), 'San Francisco':(-2.0,0.0,'right'), 'San Joaquin':(2.0,0.1,'left'),
       'San Mateo':(-2.0,-0.8,'center'), 'Santa Clara':(2.0,-0.15,'left'), 'Santa Cruz':(0,-0.8,'center'), 'Solano':(0,0.75,'center'),
       'Sonoma':(0,-0.8,'center'), 'Stanislaus':(0,-0.8,'center')}
for _, r in ld.iterrows():
    dx, dy, ha = OFF[r['name']]
    ax.text(r.dz+dx, r.ds60+dy, r['name'], fontsize=7.5, color=CORE if r.core9 else '#3F7FB5', ha=ha,
            va='center' if dy == 0 else ('bottom' if dy > 0 else 'top'), zorder=5)
ax.text(0.975, 0.97, f'slope +{slope10:.2f} points per 10 pp of growth\n(95% CI {ci10.iloc[0]:+.2f} to {ci10.iloc[1]:+.2f}; p = {p:.2f}; n = 14)',
        transform=ax.transAxes, fontsize=7.5, color=NEUTRAL, ha='right', va='top', linespacing=1.1)
h = [Line2D([],[], marker='o', ls='', mfc=CORE, mec=CORE, ms=5.5, label='core county'),
     Line2D([],[], marker='o', ls='', mfc='white', mec=ADJ, mew=1.2, ms=5.5, label='adjacent county')]
ax.legend(handles=h, loc='lower right', fontsize=7.5, handletextpad=0.3, borderaxespad=0.2, labelspacing=0.3)
ax.set_xlim(55, 146); ax.set_ylim(-3.2, 15.8)
ax.set_xticks([60, 80, 100, 120]); ax.set_yticks([0, 5, 10, 15])
ax.set_xlabel('Home-value growth, 2010–2019 (%)')
ax.set_ylabel('Change in share travelling\n60+ minutes, 2010–2019 (points)')
ax.set_title('Faster home-value growth did not clearly\nmean more long commutes across counties', **TITLE)

for ax_, L in [(ax_a,'a'), (ax_b,'b'), (ax_c,'c'), (ax_d,'d')]:
    panel_letter(ax_, L, dx=-0.19, dy=1.12, fontsize=12)

fig.savefig(f'{OUT}/Figure_2.png', dpi=300, facecolor='white')
fig.savefig(f'{OUT}/Figure_2.pdf', facecolor='white')
