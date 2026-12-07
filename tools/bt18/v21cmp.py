"""v20（今まで）と v21（IPO損切り−15%、窓あけ下げは利確なし・損切り−15%）を、ai3.py の基準（sim4・2516の保険・税引き複利）で比べる。
前半＝2008〜2017年（ルールを選んだ期間）・後半＝2018〜2026年（確かめる期間）に分けて、手法ごとの損益も出す。"""
import sys
sys.argv=['ai3.py','none']
exec(open('/home/claude/bt18/ai3.py').read().split("grp=sys.argv[1]")[0])
import io, contextlib
_ns={}; exec(open('/home/claude/bt18/methods.py').read(),_ns)
NEWIPO=_ns['ipo'](stop=0.15,tp=0.30); NEWGD,_=_ns['gd'](tp=None,stop=0.15)
OLDIPO=_ns['ipo'](); OLDGD,_=_ns['gd'](tp=0.15,stop=0.10)
def patch(base,new):
    k=['code','signal']; m=base.drop(columns=['ret','exit']).merge(new[k+['ret','exit']],on=k,how='left')
    miss=m.ret.isna().sum(); assert miss==0, miss
    return m
S0={k:v for k,v in S.items()}
S0x=dict(S0); S0x['IPO']=patch(S0['IPO'],OLDIPO); S0x['GD']=patch(S0['GD'],OLDGD)
S21=dict(S0); S21['IPO']=patch(S0['IPO'],NEWIPO); S21['GD']=patch(S0['GD'],NEWGD)
def run(nm,SS):
    global S
    S=SS; ev(nm)
    kw=dict(lev=1.3,cap_per=1e7,liq=0.02,short=sh,side_cap={'RB':0.30,'GD':0.40})
    r,t,yy=sim3(S,1e7,useP,unP,**kw)
    t['half']=np.where(t.exit<'2018-01-01','前半08-17','後半18-26')
    g=t.groupby(['side','half']).agg(回数=('net','size'),損益万=('net',lambda x:round(x.sum()/1e4)),平均pct=('ret',lambda x:round(x.mean()*100,2)),勝率=('net',lambda x:round((x>0).mean()*100)))
    print(g.unstack('half').to_string()); return t
T20=run('v20（今まで）',S0)
run('v20 作り直し確認',S0x)
T21=run('v21（12/6から）',S21)
# 候補ぜんぶ（資金の制約なし）での前半・後半
def raw(nm,d,stop=None):
    d=d.assign(h=np.where(d.signal<'2018-01-01','前半','後半'))
    for h_,x in d.groupby('h',sort=False):
        s=f' 損切り{(x.ret<=-stop+1e-9).mean()*100:.0f}%' if stop else ''
        print(f'  {nm:14s} {h_} {len(x):5d}回 平均{x.ret.mean()*100:+.2f}% 勝率{(x.ret>0).mean()*100:.0f}%{s}')
print('== 候補ぜんぶ（市場の見送り条件の前）')
raw('IPO v20',S0['IPO'],0.10); raw('IPO v21',S21['IPO'],0.15)
g0=S0['GD'][S0['GD'].mult>0]; g1=S21['GD'][S21['GD'].mult>0]
raw('窓あけ v20',g0,0.10); raw('窓あけ v21',g1,0.15)
