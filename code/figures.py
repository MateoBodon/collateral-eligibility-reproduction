"""Draw supported analytic functions; no fitting or equilibrium root search."""
from pathlib import Path
import csv
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'figures';OUT.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','mathtext.fontset':'dejavusans',
 'font.size':11.25,'axes.labelsize':11.25,'axes.titlesize':11.25,
 'xtick.labelsize':10,'ytick.labelsize':10,
 'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,
 'ps.fonttype':42,'savefig.dpi':210,'axes.titlepad':10,'hatch.linewidth':.45})
BLUE='#1D4E89';RED='#B45309';GREY='#334155';GREEN='#137B80';GUIDE='#64748B'
f=1/16;A0=1/4;S=9/16;a=1/4
def T(d):return np.maximum(1-d,0)
def c(d):return f+d*T(d)
def qe(p):return np.minimum(2,(1/(4*np.maximum(p,1e-12)))**4)
def qi(d,coef,wealth):return np.minimum(wealth,coef/np.maximum(d,1e-12))
def d0(d,coef,wealth):return A0*T(d)+qi(d,coef,wealth)+qe(d)
def dp(d,coef,wealth):return A0*T(d)+qi(d,coef,wealth)+T(d)*qe(c(d))
def save(fig,name):
 fig.savefig(OUT/f'{name}.pdf',bbox_inches='tight',pad_inches=.08,metadata={'CreationDate':None,'ModDate':None});fig.savefig(OUT/f'{name}.png',bbox_inches='tight',pad_inches=.08);plt.close(fig)
def write_rows(name,rows):
 with (OUT/name).open('w',newline='') as stream:
  writer=csv.DictWriter(stream,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)

# Full schedules plus separate close-ups retain the complete plotted curves.
fig,axes=plt.subplots(2,2,figsize=(7,6))
cases=[('Capped ineligible',1/4,1/4),('Responsive ineligible',3/16,1/2)]
rows=[]
for col,(name,coef,wealth) in enumerate(cases):
 ax=axes[0,col];x=np.linspace(.20,1.06,2201);before=x[x<a];after=x[x>a]
 ax.plot(x,d0(x,coef,wealth),color=GREY,lw=1.5,ls='--',label='No eligibility')
 ax.plot(before,d0(before,coef,wealth),color=BLUE,lw=1.8)
 ax.plot(after,dp(after,coef,wealth),color=BLUE,lw=1.8,label='With eligibility')
 ax.plot([a,a],[float(dp(a,coef,wealth)),float(d0(a,coef,wealth))],color=BLUE,lw=1.8)
 ax.axhline(S,color=RED,lw=1.0,ls=':',label=r'Supply $S=9/16$')
 ax.plot([.75],[S],'o',color=BLUE,ms=4);ax.axvspan(.20,.50,color=GREY,alpha=.09)
 ax.set(xlim=(.20,1.06),ylim=(.10,2.80),ylabel='Underlying bill demand',
  title=f'({"a" if col==0 else "b"}) {name}')
 ax.set_xticks([.25,.50,.75,1]);ax.grid(axis='y',alpha=.15)
 if col==0:ax.legend(loc='upper right',fontsize=10,frameon=False,handlelength=2.4)
 detail=axes[1,col];z=np.linspace(.50,.93,1101)
 detail.plot(z,dp(z,coef,wealth),color=BLUE,lw=1.8)
 detail.axhline(S,color=RED,lw=1.0,ls=':');detail.plot([.75],[S],'o',color=BLUE,ms=4)
 detail.set(xlim=(.50,.93),ylim=(.34,.73),ylabel='Underlying bill demand',
  title=f'({"c" if col==0 else "d"}) Adopted branch near supply')
 detail.set_xticks([.50,.60,.75,.90]);detail.grid(axis='y',alpha=.15)
 for di,control,adopted in zip(x,d0(x,coef,wealth),dp(x,coef,wealth)):
  rows.append({'case':name,'spread':float(di),'control_demand':float(control),
   'adopted_formula':float(adopted),'adopted_formula_valid':bool(di>a),'supply':S})
fig.supxlabel(r'Scarcity spread $\Delta$ (fund exit spread $L=1$)',fontsize=11.25,y=.018)
fig.subplots_adjust(left=.09,right=.98,bottom=.10,top=.93,wspace=.28,hspace=.42)
save(fig,'equilibrium_comparison');write_rows('equilibrium_curves.csv',rows)

# Only the exact known control and exact fee/elasticity pair are marked.
def qe_unique(p):return np.minimum(3,(.5/np.maximum(p,1e-12))**1.5)
def d0_unique(d):return A0*T(d)+qi(d,1/4,1)+qe_unique(d)
def dp_unique(d):return A0*T(d)+qi(d,1/4,1)+T(d)*qe_unique(c(d))
fig,axes=plt.subplots(1,2,figsize=(7,3.65));d=np.linspace(.48,.53,701);us=13/8
axes[0].plot(d,d0_unique(d)-us,'--',color=GREY,lw=1.7,label='No eligibility')
axes[0].plot(d,dp_unique(d)-us,color=BLUE,lw=1.8,label='With eligibility')
axes[0].axhline(0,color=RED,lw=1.0,ls=':');axes[0].plot([.5],[0],'o',color=GREY,ms=4)
axes[0].set(xlim=(.48,.53),ylim=(-.13,.11),title='(a) Demand shift at the control',
 xlabel=r'Scarcity spread $\Delta$ ($L=1$)',ylabel=r'Excess bill demand, $D-S$')
axes[0].set_xticks([.48,.50,.52]);axes[0].legend(frameon=False,loc='lower left',fontsize=10)
axes[0].grid(axis='y',alpha=.15)
eps=np.linspace(1.000001,1.5,701)
lower=(eps-1)**2/(4*(2*eps-1));upper=(2**(1-1/eps)-1)/4
axes[1].fill_between(eps,lower,upper,where=lower<upper,facecolor='#E6F0F0',
 hatch='///',edgecolor=GREEN,linewidth=.3)
axes[1].plot(eps,upper,color=BLUE,lw=1.7,ls='--',label='Upper fee bound')
axes[1].plot(eps,lower,color=GREEN,lw=1.7,label='Lower fee bound')
axes[1].plot([1.5],[1/16],'o',color=RED,ms=4)
axes[1].set(xlim=(.99,1.53),ylim=(0,.075),title='(b) Sufficient fee interval',
 xlabel=r'Eligible demand elasticity $\varepsilon$',ylabel=r'Normalized fee $\beta=bf=f/L$')
axes[1].set_xticks([1,1.25,1.5]);axes[1].legend(frameon=False,loc='upper left',fontsize=10)
axes[1].grid(axis='y',alpha=.15)
fig.subplots_adjust(left=.095,right=.98,bottom=.19,top=.87,wspace=.42)
save(fig,'unique_reversal')
write_rows('unique_reversal_curves.csv',[{'spread':float(di),'control_demand':float(dc),
 'eligible_demand':float(de),'supply':us} for di,dc,de in zip(d,d0_unique(d),dp_unique(d))])
write_rows('unique_fee_bounds.csv',[{'elasticity':float(ei),'lower_fee_bound':float(lo),
 'upper_fee_bound':float(hi)} for ei,lo,hi in zip(eps,lower,upper)])

# Expenditure classification, not a complete equilibrium-reversal boundary.
fig,ax=plt.subplots(figsize=(6.4,4.05));share=np.linspace(0,1,401)
ax.fill_between(share,1-share,1.5,facecolor='#E6F0F0',hatch='///',edgecolor=GREEN,linewidth=.3)
ax.fill_between(share,0,1-share,color=GREY,alpha=.06)
ax.plot(share,1-share,color=GREEN,lw=1.8)
ax.set(xlim=(0,1),ylim=(0,1.5),
 xlabel=r'Fixed obligation as a share of collateral capacity, $m/W$',
 ylabel=r'Activity curvature $\rho$',title='Fixed obligations restrain the total collateral response')
ax.text(.43,1.05,'Expenditure nondecreasing\nat every positive cost',ha='center',fontsize=10,bbox=dict(facecolor='#E6F0F0',edgecolor='none',pad=2))
ax.text(.64,.60,r'$\rho\geq1-m/W$',color=GREEN,fontsize=13,bbox=dict(facecolor='#E6F0F0',edgecolor='none',pad=1.5))
ax.text(.04,.12,'Expenditure decreases\non some cost interval',fontsize=10)
ax.text(.98,1.37,r"$V'(x)=Kx^{-\rho}$; $Q=m+kx\leq W$",ha='right',fontsize=10,bbox=dict(facecolor='#E6F0F0',edgecolor='none',pad=1.5))
ax.set_xticks([0,.25,.50,.75,1]);ax.set_yticks([0,.25,.50,.75,1,1.5]);ax.grid(alpha=.12)
fig.subplots_adjust(left=.105,right=.97,bottom=.18,top=.88);save(fig,'activity_boundary')
(OUT/'README.md').write_text('''# Reading and reproducing the figures

The figures draw explicit analytic functions from the article. They contain no
empirical estimates, fitted parameters, or numerical equilibrium-root search.

1. `equilibrium_comparison.pdf`: full schedules for the two distinct multiple-
   equilibrium constructions, followed by larger views near supply. Shading in
   the full panels excludes eligible equilibria; dots mark the exact equilibrium
   at spread 3/4. The vertical adoption segment contains all optimal mixtures at
   the tie. Supply is 9/16 in both economies.
2. `unique_reversal.pdf`: the exact third construction near its control spread,
   plus the sufficient lower and upper fee bounds in the unique-reversal theorem.
   Markers denote the exact control and (elasticity, normalized fee) = (3/2, 1/16).
   No numerical eligible root is marked. The fee panel requires the theorem's
   wealth slack and supply choice; it is not the exact boundary for all reversals
   and does not imply a fixed-fee near-unit limit.
3. `activity_boundary.pdf`: the exact expenditure classification for marginal
   activity value V'(x)=K x^(-rho), with rho>0. The condition rules out a scarcity
   increase where both regimes clear and the control spread is unique. Below the
   line, reversal is a separate question. The right endpoint is the limiting
   pure-fixed case m=W; rho=0 is outside the domain.

Spreads in the demand figures use b=1 and exit spread L=1. Bill quantities,
wealth, and supply use the same model market-value unit. Activity shares and
curvature are dimensionless. Line styles, shading patterns, and captions make
the comparisons understandable without relying only on color.

The CSV files record line-drawing coordinates:

- `equilibrium_curves.csv` identifies the economy in `case`, and records `spread`,
  `control_demand`, and `supply`. `adopted_formula` is the post-adoption formula
  D+ only where `adopted_formula_valid` is true. The adoption-tie segment is
  constructed separately; this column is not the full equilibrium correspondence.
- `unique_reversal_curves.csv` records `spread`, `control_demand`,
  `eligible_demand`, and the third economy's `supply`; Figure 2(a) subtracts that
  supply to display excess bill demand.
- `unique_fee_bounds.csv` records `elasticity`, `lower_fee_bound`, and
  `upper_fee_bound`. Fees are normalized as beta=bf=f/L. These are the theorem's
  sufficient bounds, conditional on its wealth slack and supply choice.

The root [reproduction guide](../REPRODUCE.md) explains figure regeneration
and comparison with the supplied coordinates.
''')
print(json.dumps({'figures':['equilibrium_comparison.pdf','unique_reversal.pdf','activity_boundary.pdf'],
 'equilibrium_root_search':False,'multiple_example_coordinates':len(rows),
 'unique_example_coordinates':len(d),'fee_bound_coordinates':len(eps)}))
