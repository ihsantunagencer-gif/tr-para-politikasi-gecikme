from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
(ROOT / "figures").mkdir(exist_ok=True)
import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.unicode_minus':True,
 'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':0.6,'xtick.major.width':0.6,'ytick.major.width':0.6})
tr = lambda v,d=0: (f'{v:.{d}f}').replace('-','−').replace('.',',')
fmtax = FuncFormatter(lambda v,p: tr(v,0))
BLUE='#1f5fbf'; GREY='#8a8a8a'; DARK='#333333'; SHADE='#efefef'
df=pd.read_csv(ROOT / 'data' / 'processed' / 'analiz_tablosu.csv'); df['d']=pd.PeriodIndex(df.month,freq='M').to_timestamp()
df=df[(df.month>='2020-02')&(df.month<='2026-10')]
T=lambda m: pd.Timestamp(m+'-01')
# ---- Figure 1
fig,(a1,a2)=plt.subplots(2,1,figsize=(6.3,5.0),sharex=True,gridspec_kw={'height_ratios':[1.1,1],'hspace':0.12})
for ax in (a1,a2):
    ax.axvspan(T('2021-09'),T('2023-05')+pd.offsets.MonthEnd(0),color=SHADE,zorder=0)
    ax.axvspan(T('2023-06'),T('2026-10')+pd.offsets.MonthEnd(0),color='#e4ebf6',zorder=0)
    for m,c in [('2020-09','S0'),('2021-09','L1'),('2022-08','L2'),('2023-06','S1'),('2024-12','E1')]:
        ax.axvline(T(m),color=GREY,ls=(0,(3,3)),lw=0.6,zorder=1)
    ax.axvline(T('2023-12'),color=BLUE,lw=0.8,zorder=1)
    ax.grid(axis='y',color='#dddddd',lw=0.4); ax.yaxis.set_major_formatter(fmtax)
a1.plot(df.d,df.policy_end,color=GREY,ls='--',lw=1.2,label='Politika faizi')
a1.plot(df.d,df.real_exante_policy,color=DARK,lw=1.4,label='Beklenen reel faiz')
a1.axhline(0,color='black',lw=0.6)
a1.set_ylabel('Yüzde'); a1.set_ylim(-25,55)
for m,c in [('2020-09','S0'),('2021-09','L1'),('2022-08','L2'),('2023-06','S1'),('2024-12','E1')]:
    a1.text(T(m),53,' '+c,fontsize=7,color='#555555',va='top')
a1.text(T('2021-11'),28,'Gevşek rejim',fontsize=7,color='#555555'); a1.text(T('2025-03'),-23,'Sıkı rejim',fontsize=7,color='#555555')
a1.legend(loc='upper left',bbox_to_anchor=(0.0,0.9),frameon=False,fontsize=7)
a1.set_title('(a) Politika faizi ve beklenen reel faiz',loc='left',fontsize=8)
a2.plot(df.d,df.piC,color=BLUE,lw=1.4)
a2.set_ylabel('Aylık % değişim'); a2.set_ylim(0,14)
a2.set_title('(b) Aylık çekirdek enflasyon (C, mevsimsellikten arındırılmış)',loc='left',fontsize=8)
a2.annotate('Reel faiz pozitife\ndöndü (Aralık 2023)',xy=(T('2023-12'),11),xytext=(T('2024-03'),11.5),fontsize=7,color=BLUE,arrowprops=dict(arrowstyle='-',color=BLUE,lw=0.6))
a2.annotate(f"Aralık 2021: {tr(df.loc[df.month=='2021-12','piC'].iloc[0],1)}",xy=(T('2021-12'),13.0),xytext=(T('2020-03'),12.2),fontsize=7,arrowprops=dict(arrowstyle='-',lw=0.6))
import matplotlib.dates as mdates
a2.xaxis.set_major_locator(mdates.YearLocator()); a2.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
a2.set_xlim(T('2020-02'),T('2026-10')+pd.offsets.MonthEnd(0))
fig.savefig(str(ROOT / 'figures') + '/sekil1.png',dpi=300,bbox_inches='tight'); fig.savefig(str(ROOT / 'figures') + '/sekil1.pdf',bbox_inches='tight')
# ---- Figure 2
D={'S0':"0.26 0.30 1.24 0.48 -0.47 -0.41 0.21 0.25 -0.55 1.43 -0.08 -0.30 0.59 0.40 2.20 11.90 4.41 2.57 3.10",
'L1':"0.43 0.25 2.04 11.74 4.26 2.41 2.94 2.62 1.61 2.13 2.42 2.06 1.32 1.72 1.51 1.61 4.47 1.00 1.21",
'L2':"-0.29 -1.03 -0.64 -0.84 -0.74 2.12 -1.35 -1.14 -0.64 0.03 0.51 5.59 4.73 0.78 -0.26 -0.53 0.06 1.88 -0.04",
'S1':"0.80 5.88 5.02 1.07 0.03 -0.24 0.35 2.17 0.25 0.60 -0.09 -0.14 -1.12 -0.62 -0.50 -0.65 -0.99 -0.74 -0.80",
'E1':"-0.03 1.00 -0.67 -0.57 0.24 -0.39 -0.37 -0.36 -0.79 -0.35 -0.67 -0.52 -0.53 0.01 -0.72 -0.45 -0.10 -0.37 -0.61"}
EV=[('L1','Eylül 2021 gevşeme',1,0.69),('S1','Haziran 2023 sıkılaştırma',-1,1.27),('S0','Eylül 2020 sıkılaştırma',-1,0.50),('L2','Ağustos 2022 gevşeme',1,0.50),('E1','Aralık 2024 gevşeme (sıkı rejimde)',1,0.50)]
fig,axs=plt.subplots(5,1,figsize=(6.3,8.6),sharex=True,gridspec_kw={'hspace':0.55})
k=np.arange(19); LO,HI=-2.2,6.8
for ax,(code,lab,sg,thr) in zip(axs,EV):
    d=np.array([float(v) for v in D[code].split()])
    first=next((i for i in range(18) if sg*d[i]>=thr and sg*d[i+1]>=thr),None)
    cols=[BLUE if sg*v>=thr else '#bdbdbd' for v in d]
    alph=[1 if i==first else (0.45 if sg*v>=thr else 1) for i,v in enumerate(d)]
    for i,v in enumerate(d):
        ax.bar(i,np.clip(v,LO,HI),width=0.62,color=cols[i],alpha=alph[i],zorder=2)
        txt=tr(v,2) if abs(v)<HI else tr(v,1)+'↑'
        if v>=0: ax.text(i,min(v,HI)+0.15,txt,ha='center',va='bottom',fontsize=5.6,color='#222222',zorder=4,bbox=dict(fc='white',ec='none',pad=0.4,alpha=0.85))
        else: ax.text(i,v-0.15,txt,ha='center',va='top',fontsize=5.6,color='#222222',zorder=4,bbox=dict(fc='white',ec='none',pad=0.4,alpha=0.85))
    ax.axhline(0,color='black',lw=0.6); ax.axhline(sg*thr,color='#555555',ls=(0,(4,3)),lw=0.7)
    ax.text(18.55,sg*thr,f"eşik {'+' if sg>0 else '−'}{tr(thr,2)}",fontsize=6.3,va='center',color='#555555')
    ax.axvline(9.5,color=GREY,ls=':',lw=0.7)
    ax.set_ylim(LO-0.9,HI+0.9); ax.set_yticks([-2,0,2,4,6]); ax.yaxis.set_major_formatter(fmtax)
    ax.grid(axis='y',color='#eeeeee',lw=0.4,zorder=0); ax.tick_params(labelsize=7)
    res='18 ayda belirgin değişim yok' if first is None else f'ilk belirgin ay: k = {first}'
    ax.set_title(f'{code} · {lab}',loc='left',fontsize=8,fontweight='bold')
    ax.set_title(res,loc='right',fontsize=7.5,color=BLUE if first is not None else '#555555')
    if first is not None: ax.bar(first,np.clip(d[first],LO,HI),width=0.62,color=BLUE,zorder=3,edgecolor='black',lw=0.6)
axs[0].text(9.6,HI+0.5,'9. aydan sonrası: uzatılmış pencere',fontsize=6.3,color='#555555',va='top')
axs[2].set_ylabel('Baz düzeyden sapma (puan)',fontsize=7.5)
axs[-1].set_xticks(k); axs[-1].set_xlabel('Olaydan sonraki ay (k)'); axs[-1].set_xlim(-0.6,18.5)
fig.savefig(str(ROOT / 'figures') + '/sekil2.png',dpi=300,bbox_inches='tight'); fig.savefig(str(ROOT / 'figures') + '/sekil2.pdf',bbox_inches='tight')
print('ok')
