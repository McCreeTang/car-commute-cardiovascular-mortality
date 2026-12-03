
"""Figure 5 (attributable burden) — redrawn. Own matplotlib code.
All numbers are read from results/*.csv of the repository; nothing typed by hand."""
import numpy as np, pandas as pd, matplotlib as mpl, matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

REPO = 'repo'
MM = 1/25.4
BLUE, RED, NEUT, BG = '#1F4E9A', '#C8402A', '#4D4D4D', '#BDBDBD'
AGE = {'16_34':'#F4A259','35_44':'#E4572E','45_54':'#A23B72','55_64':'#4F518C','65plus':'#2C2C54'}
AGE_LAB = {'16_34':'16–34','35_44':'35–44','45_54':'45–54','55_64':'55–64','65plus':'65+'}
BASE, SMALL, TITLE, LETTER = 8.5, 7.5, 9, 12
mpl.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Arial','Helvetica','DejaVu Sans'],
    'font.size':BASE,'axes.titlesize':TITLE,'axes.labelsize':BASE,'xtick.labelsize':SMALL,'ytick.labelsize':BASE,
    'axes.spines.top':False,'axes.spines.right':False,'xtick.direction':'out','ytick.direction':'out',
    'axes.linewidth':0.8,'pdf.fonttype':42,'ps.fonttype':42,'savefig.dpi':300,'figure.facecolor':'white'})
LW, CAP, MS = 1.2, 2.5, 6

# ---------------- data ----------------
b = pd.read_csv(f'{REPO}/results/burden_results.csv')
m = b[(b.target_year==2019)&(b.counterfactual=='cf1_2010_distribution')&(b.county_group=='all14')
      &(b.period=='primary (2010-2019)')]
tot = m[(m.age_band=='35plus')&(m.net_sitting_fraction.isin(['U(0,1)','not_applicable']))]
def row(scen):
    r = tot[tot.scenario==scen].iloc[0]
    return float(r.attr_deaths_median), float(r.attr_deaths_lo95), float(r.attr_deaths_hi95), float(r.baseline_deaths_median)
A = {s: row(s) for s in ['A','B','C','D']}
E = {s: row(s) for s in ['E_both','E_men']}
cA = m[(m.scenario=='A')&(m.net_sitting_fraction=='U(0,1)')]
C = {ab: tuple(100*cA[cA.age_band==ab].iloc[0][['attributable_fraction_median','attributable_fraction_lo95','attributable_fraction_hi95']].astype(float))
     for ab in ['35_44','45_54','55_64','65plus','35plus']}
e = pd.read_csv(f'{REPO}/results/exposure_distributions.csv')
dd = e[(e.county_group=='all14')&(e.mode_def=='car')&(e.metric=='mean_weekly_hours')
       &(e.universe=='all residents')&(e.days_per_week==4.5)]
D = dd.pivot_table(index='age_band', columns='year', values='value')
p = pd.read_csv(f'{REPO}/results/burden_post2020_scenario.csv')
pr = p[(p.county_group=='all14')&(p.age_band=='35plus')&(p.scenario=='A')&(p.counterfactual=='2019_distribution_kept')].iloc[0]
REV = (float(pr.attr_deaths_median), float(pr.reversal_fraction_median), float(pr.reversal_fraction_lo95), float(pr.reversal_fraction_hi95))

# plotted-values table
rows = []
for s,(md,lo,hi,bl) in A.items(): rows.append(dict(panel='a',item=f'scenario {s}',quantity='attributable deaths/yr, ages 35+',estimate=md,lo95=lo,hi95=hi,baseline_deaths=bl))
for s,(md,lo,hi,bl) in E.items(): rows.append(dict(panel='b',item=f'scenario {s}',quantity='attributable deaths/yr, ages 35+',estimate=md,lo95=lo,hi95=hi,baseline_deaths=bl))
for ab,(md,lo,hi) in C.items(): rows.append(dict(panel='c',item=ab,quantity='attributable fraction, % of CVD deaths, scenario A',estimate=md,lo95=lo,hi95=hi,baseline_deaths=np.nan))
for ab in D.index:
    for yr in D.columns: rows.append(dict(panel='d',item=f'{ab} {yr}',quantity='mean weekly car-commute hours per resident (4.5 days/wk)',estimate=D.loc[ab,yr],lo95=np.nan,hi95=np.nan,baseline_deaths=np.nan))
rows.append(dict(panel='d',item='annotation 2024 vs 2019, scenario A',quantity='attributable deaths/yr change; reversal fraction (lo95,hi95)',estimate=REV[0],lo95=REV[2],hi95=REV[3],baseline_deaths=REV[1]))
pd.DataFrame(rows).to_csv('Figure_5_plotted_values.csv', index=False)

# ---------------- helpers ----------------
def fmt(md,lo,hi,nd):
    f = lambda v: f'{v:.{nd}f}'.replace('-', '−')
    return f'{f(md)} ({f(lo)} to {f(hi)})'

def forest(ax, labels, vals, colors, markers, bold_idx, nd, header, xlim, xlab, harm_text=True):
    n = len(labels); ys = np.arange(n)[::-1]
    for i,(lab,(md,lo,hi),col,mk) in enumerate(zip(labels, vals, colors, markers)):
        y = ys[i]
        if i == bold_idx:
            ax.axhspan(y-0.42, y+0.42, color='#E6E6E6', zorder=0, lw=0)
        ax.errorbar(md, y, xerr=[[md-lo],[hi-md]], fmt=mk, ms=MS, color=col, mfc=col, mec=col,
                    lw=LW, elinewidth=LW, capsize=CAP, capthick=LW, zorder=3)
        ax.text(1.04, y, fmt(md,lo,hi,nd), transform=ax.get_yaxis_transform(), ha='left', va='center',
                fontsize=SMALL, color='black' if i==bold_idx else NEUT, fontweight='bold' if i==bold_idx else 'normal')
    ax.axvline(0, color=NEUT, lw=0.8, zorder=1)
    ax.set_yticks(ys); ax.set_yticklabels(labels)
    for i,t in enumerate(ax.get_yticklabels()):
        if i == bold_idx: t.set_fontweight('bold')
    ax.set_ylim(-0.7, n-0.3); ax.set_xlim(*xlim)
    ax.text(1.04, n-0.35, header, transform=ax.get_yaxis_transform(), ha='left', va='center', fontsize=SMALL, color=NEUT)
    ax.set_xlabel(xlab)
    ax.tick_params(axis='y', length=0)
    ax.spines['left'].set_visible(False)
    return ys

# ---------------- figure ----------------
fig = plt.figure(figsize=(185*MM, 158*MM))
gs = GridSpec(2, 2, figure=fig, left=0.135, right=0.862, top=0.925, bottom=0.095,
              wspace=0.95, hspace=0.62, width_ratios=[1,1], height_ratios=[1,1.15])
axa = fig.add_subplot(gs[0,0]); axb = fig.add_subplot(gs[0,1])
axc = fig.add_subplot(gs[1,0]); axd = fig.add_subplot(gs[1,1])

# (a) generic-sitting scenarios
labs_a = ['Central slope\n(primary, A)', 'Low slope (B)', 'High slope (C)', 'Fatal + non-fatal\nslope (D)']
vals_a = [A[s][:3] for s in ['A','B','C','D']]
forest(axa, labs_a, vals_a, [BLUE,NEUT,NEUT,NEUT], ['o']*4, 0, 1, 'deaths/yr (95% UI)', (-6, 56),
       'Attributable cardiovascular deaths\nper year, ages 35+')
axa.set_xticks([0,10,20,30,40,50])
axa.set_title('Generic-sitting risk: 3 to 20 deaths a year\nacross slope assumptions', loc='left', pad=14)
axa.text(-1.5, 3.72, '← protective', ha='right', va='center', fontsize=SMALL, color=NEUT)
axa.text(1.5, 3.72, 'harmful →', ha='left', va='center', fontsize=SMALL, color=NEUT)

# (b) driving-specific
labs_b = ['Both sexes\n(extrapolated)', 'Men only\n(as source cohort)']
vals_b = [E[s][:3] for s in ['E_both','E_men']]
forest(axb, labs_b, vals_b, [RED,RED], ['D','D'], -1, 0, 'deaths/yr (95% UI)', (-60, 400),
       'Attributable cardiovascular deaths\nper year, ages 35+')
axb.set_xticks([0,100,200,300,400])
axb.set_title('Driving-specific risk: larger,\nbut intervals span zero', loc='left', pad=14)
axb.axvline(A['A'][0], ymin=0, ymax=0.84, color=BLUE, lw=0.9, ls=(0,(3,2)), zorder=2)
axb.text(A['A'][0]+10, -0.55, f'primary generic-sitting\nestimate, {A["A"][0]:.1f}', ha='left', va='bottom', fontsize=SMALL, color=BLUE)
axb.text(-10, 1.72, '← protective', ha='right', va='center', fontsize=SMALL, color=NEUT)
axb.text(10, 1.72, 'harmful →', ha='left', va='center', fontsize=SMALL, color=NEUT)

# (c) attributable fraction by age band
bands = ['35_44','45_54','55_64','65plus']
vals_c = [C[ab] for ab in bands]
ys = forest(axc, [AGE_LAB[a] for a in bands], vals_c, [AGE[a] for a in bands], ['o']*4, -1, 3, '% (95% UI)', (-0.01, 0.26),
       'Cardiovascular deaths attributable to the\n2010–2019 lengthening (% of all CVD deaths)')
axc.set_xticks([0,0.05,0.10,0.15,0.20,0.25]); axc.set_xticklabels(['0','0.05','0.10','0.15','0.20','0.25'])
axc.set_title('As a share of deaths, the burden is largest\nat 45–54 and smallest at 65+', loc='left', pad=14)
tot_c = C['35plus'][0]
axc.axvline(tot_c, color=BLUE, lw=0.9, ls=(0,(3,2)), zorder=2)
axc.text(tot_c+0.005, 3.62, f'all ages 35+: {tot_c:.3f}%', ha='left', va='center', fontsize=SMALL, color=BLUE)
axc.set_ylabel('Age band (years)')
axc.yaxis.set_label_coords(-0.26, 0.5)

# (d) weekly car-commute hours by age band
order = ['35_44','45_54','55_64','16_34','65plus']
pre, post = [2010, 2019], [2021, 2022, 2023, 2024]
axd.axvspan(2019.6, 2024.9, color='#F0F0F0', zorder=0, lw=0)
for ab in order:
    col = AGE[ab]
    axd.plot(pre, D.loc[ab, pre], ls=(0,(3,2)), lw=1.3, color=col, zorder=2)
    axd.plot(post, D.loc[ab, post], ls='-', lw=1.3, color=col, zorder=2)
    axd.plot(pre+post, D.loc[ab, pre+post], 'o', ms=3.8, color=col, zorder=3)
offs = {'35_44': 0.11, '45_54': -0.11, '55_64': 0.05, '16_34': -0.06}
for ab in order:
    axd.text(2025.1, D.loc[ab,2024] + offs.get(ab,0), AGE_LAB[ab], ha='left', va='center', fontsize=SMALL, color=AGE[ab])
pos = axd.get_position(); axd.set_position([pos.x0, pos.y0, pos.width*1.22, pos.height])
axd.set_xlim(2009.3, 2026.3); axd.set_ylim(0, 3.35)
axd.set_xticks([2010, 2019, 2021, 2024]); axd.set_xticklabels(['2010','2019','2021','2024'])
for t, ha in zip(axd.get_xticklabels(), ['center','right','left','center']): t.set_ha(ha)
axd.set_yticks([0,1,2,3])
axd.set_ylabel('Car-commute hours per week,\nmean per resident')
axd.set_xlabel('Survey year')
axd.set_title('Car-commute time fell after 2020 and\nhad partly returned by 2024', loc='left', pad=14)
axd.text(2022.25, 3.22, 'no 2020\nmicrodata', ha='center', va='top', fontsize=SMALL, color=NEUT)
axd.text(2010, 1.22, f'2024 vs 2019: {REV[0]:.1f} deaths/yr,\n{100*REV[1]:.0f}% ({100*REV[2]:.0f}–{100*REV[3]:.0f}%) of the\n2010–2019 burden reversed'.replace('-', '−'),
         ha='left', va='center', fontsize=SMALL, color=BLUE)

for ax, L in zip([axa,axb,axc,axd], 'abcd'):
    ax.text(-0.38 if ax in (axa,axc) else -0.33, 1.12, L, transform=ax.transAxes, fontsize=LETTER, fontweight='bold', va='bottom', ha='left')

fig.savefig('Figure_5.png', dpi=300); fig.savefig('Figure_5.pdf')
print('saved')
