"""Render a static, reproducible dashboard preview from the cleaned fact."""
from pathlib import Path
import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
ROOT=Path(__file__).resolve().parents[1]
d=pd.read_csv(ROOT/'data/clean/FactSessions.csv')
bg='#f4f5fa';ink='#1e2635';muted='#5d6778';line='#e1e5ee';primary='#5842aa';green='#197e70';soft='#eeeafa';white='#ffffff'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':ink,'xtick.color':muted,'ytick.color':muted,'axes.spines.top':False,'axes.spines.right':False})
f=plt.figure(figsize=(15.5,10.8),dpi=140,facecolor=bg)
def box(x,y,w,h,fc=white,ec=line,rad=.008):
    f.add_artist(FancyBboxPatch((x,y),w,h,boxstyle=f'round,pad=.004,rounding_size={rad}',transform=f.transFigure,fc=fc,ec=ec,lw=1,zorder=0))
def t(x,y,s,size=11,weight='normal',color=ink,**kw):f.text(x,y,s,fontsize=size,fontweight=weight,color=color,**kw)
t(.035,.966,'COMMERCE LENS  /  DIGITAL ANALYTICS',11,'bold',primary);t(.035,.925,'Website conversion performance',28,'bold');t(.035,.899,'Session-level purchase outcomes and engagement patterns',12,'normal',muted)
t(.792,.956,'HISTORICAL RESEARCH SAMPLE',9,'bold',primary);t(.792,.932,'12,330 sampled sessions',14,'bold');t(.792,.909,'One-year window · UCI, 2018',10,'normal',muted)
box(.035,.837,.93,.043)
for x,label in zip([.048,.20,.36,.51,.70],['Month  ▾  All months','Visitor  ▾  All visitors','Day type  ▾  All days','Traffic code  ▾  All codes','□  Exclude repeated vectors']):
    t(x,.853,label,10,'bold',muted)
t(.936,.853,'Reset',10,'bold',primary,ha='right')
n=len(d);p=d.Purchased.sum();rate=d.Purchased.mean();pg=d.ProductPages.mean()
items=[('Purchase conversion',f'{rate*100:.1f}%',f'{p:,} purchased / {n:,} sessions'),('Sessions',f'{n:,}','125 after-first repeats retained'),('Purchased sessions',f'{p:,}','Binary purchase outcome'),('Avg. product pages',f'{pg:.1f}','Per session · all outcomes')]
for i,(label,value,detail) in enumerate(items):
    x=.035+i*.237
    fc='#272148' if i==0 else white
    box(x,.728,.219,.09,fc,fc if i==0 else line)
    co=white if i==0 else ink; sub='#d6cfef' if i==0 else muted
    t(x+.013,.792,label,10,'bold',sub);t(x+.013,.754,value,25,'bold',co);t(x+.013,.738,detail,9,'normal',sub)
for x,y,w,h in [(.035,.452,.525,.255),(.575,.452,.39,.255),(.035,.173,.525,.26),(.575,.173,.39,.26)]:box(x,y,w,h)
t(.052,.68,'Conversion by month',15,'bold');t(.052,.66,'Purchase share of sampled sessions · counts beneath bars',10,'normal',muted)
m=d.groupby('MonthNumber').Purchased.agg(['size','mean']).reindex(range(1,13));ax=f.add_axes([.07,.514,.473,.127]);v=m['mean']*100
bars=ax.bar(np.arange(12),v.fillna(0),color=[green if i==10 else primary for i in range(12)],width=.63)
ax.set_ylim(0,30);ax.set_yticks([0,10,20,30],['0%','10%','20%','30%']);ax.set_xticks(np.arange(12),[name+'\n'+(f'{int(n):,}' if pd.notna(n) else '—') for name,n in zip(['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'],m['size'])],fontsize=8.5);ax.grid(axis='y',color=line);ax.set_axisbelow(True);ax.spines[['left','bottom']].set_color(line)
for i,(_,r) in enumerate(m.iterrows()):
    ax.text(i,r['mean']*100+1 if pd.notna(r['mean']) else 1,f'{r["mean"]*100:.1f}%' if pd.notna(r['mean']) else '—',ha='center',fontsize=8,color=ink)
t(.053,.462,'Highest selected month: Nov (25.4%, 2,998 sessions). — means no sample.',9,'normal',muted)
t(.593,.68,'Visitor segment conversion',15,'bold');t(.593,.66,'Purchase share and sample size',10,'normal',muted)
g=d.groupby('VisitorSegment').Purchased.agg(['size','mean']).reindex(['Returning','New','Other']);ax=f.add_axes([.65,.515,.272,.127]);ax.barh(g.index,g['mean']*100,color='#795dcb',height=.46);ax.invert_yaxis();ax.set_xlim(0,34);ax.set_xticks([]);ax.spines[['left','bottom']].set_visible(False)
for i,(_,r) in enumerate(g.iterrows()):ax.text(r['mean']*100+.7,i,f'{r["mean"]*100:.1f}% · {int(r["size"]):,}',va='center',fontsize=9)
t(.593,.469,'Visitor labels are source categories, not proof of loyalty.',9,'normal',muted)
t(.052,.405,'Product page engagement',15,'bold');t(.052,.385,'Conversion by product-related page count',10,'normal',muted)
e=d.groupby('PageBandOrder').Purchased.agg(['size','mean']).reindex(range(1,7));ax=f.add_axes([.102,.215,.409,.148]);names=['0','1–5','6–15','16–30','31–60','61+'];ax.barh(names,e['mean']*100,color='#795dcb',height=.5);ax.invert_yaxis();ax.set_xlim(0,34);ax.set_xticks([]);ax.spines[['left','bottom']].set_visible(False)
for i,(_,r) in enumerate(e.iterrows()):ax.text(r['mean']*100+.6,i,f'{r["mean"]*100:.1f}% · {int(r["size"]):,} sessions',va='center',fontsize=9)
t(.052,.188,'Small cohorts (<100 sessions) are descriptive only. No causal effect is implied.',9,'normal',muted)
t(.593,.405,'Traffic code performance',15,'bold');t(.593,.385,'Top eight codes by sampled session volume',10,'normal',muted)
traffic=d.groupby('TrafficCode').Purchased.agg(['size','sum','mean']).sort_values('size',ascending=False).head(8)
xs=[.596,.735,.796,.865,.947]; labs=['Traffic code','Sessions','Purchased','Rate','vs. selection']
for i,(x,l) in enumerate(zip(xs,labs)):t(x,.365,l,8.5,'bold',muted,ha='left' if i==0 else 'right')
for i,(code,r) in enumerate(traffic.iterrows()):
    y=.346-i*.0195; gap=100*(r['mean']-rate)
    vals=[f'Code {code}',f'{int(r["size"]):,}',f'{int(r["sum"]):,}',f'{100*r["mean"]:.1f}%',('0.0 pp' if abs(gap)<.05 else f'{gap:+.1f} pp')]
    for j,(x,v) in enumerate(zip(xs,vals)):t(x,y,v,9,'bold' if j==3 else 'normal',('#ad6527' if gap<=-.05 else green if gap>=.05 else muted) if j==4 else ink,ha='left' if j==0 else 'right')
    f.add_artist(plt.Line2D([.594,.947],[y-.006,y-.006],transform=f.transFigure,color=line,lw=.55))
t(.593,.182,'Source codes only; no channel names or acquisition costs.',8.5,'normal',muted)
box(.035,.069,.93,.086,'#eae6f8','#d7cfef')
t(.053,.132,'What stands out',12,'bold',primary);t(.053,.112,'New visitors converted at 24.9% vs 13.9% for returning.',10);t(.053,.092,'61+ product pages: 26.2% conversion (1,677 sessions).',10)
t(.575,.132,'Suggested next check',12,'bold',primary);t(.575,.112,'Review traffic code 3: 2,052 sessions, 8.8% conversion.',10);t(.575,.092,'Map source codes before evaluating landing/checkout paths.',10)
t(.035,.039,'Source: Sakar & Kastro (2018), UCI Online Shoppers Purchasing Intention · CC BY 4.0 · Historical sample, not a causal or revenue analysis.',9,'normal',muted)
t(.035,.021,'Static preview of full-scope dashboard. Interactive filters, sensitivity analysis and dynamic insights in index.html.',9,'normal',muted)
f.savefig(ROOT/'preview.png',facecolor=bg,dpi=140);plt.close(f)
