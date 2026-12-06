import sys; sys.argv=["x","a"]; exec(open("/home/claude/bt18/lock.py").read().split("V={")[0])
r,t,yy=sim4(S,1e7,useP,unP,lev=1.3,cap_per=1e7,liq=0.02,short=sh,side_cap={'RB':0.30,'GD':0.40})
us=_usof(t); hp=base_hedge(us,1e7)
t2=t.copy(); t2['exit']=pd.to_datetime(t2.exit); d=t2.groupby('exit').net.sum().reindex(DAYS,fill_value=0)
x=d+hp-np.maximum(us-1e7,0)*0.028/250; m=mtm(t,1e7)+hp
G=ugain(t)
# 分解：買値からの損益・ピークからの含み益消失・口座のDD
eq=m.cumsum(); dd=eq-eq.cummax()
pickle.dump(dict(x=x,m=m,G=G,us=us,t=t),open('base_series.pkl','wb'))
print('単利',round(x.sum()/1e4),'MTM最大DD',round(dd.min()/1e4),'日付',dd.idxmin().date())
Gp=G.clip(lower=0); 
print('買値からの含み損 最小',round(G.min()/1e4),'万 含み益 最大',round(G.max()/1e4),'万')
# 口座DDの深い5回：その時の含み益の減少と実現損益の寄与
dd_y=dd.groupby(dd.index.year).min()
lowd=dd.idxmin(); pk=eq.loc[:lowd].idxmax(); print('最大DD区間',pk.date(),'→',lowd.date(),' 口座',round((eq[lowd]-eq[pk])/1e4),'万 その間の含み益の変化',round((G[lowd]-G[pk])/1e4),'万 実現損益',round(x.loc[pk:lowd].iloc[1:].sum()/1e4),'万')
# 回復日数
rec=eq.loc[lowd:][eq.loc[lowd:]>=eq[pk]]; print('回復',rec.index[0].date() if len(rec) else 'なし', (rec.index[0]-pk).days if len(rec) else '')
# 全期間で深いDD上位5
peaks=[];e=eq.values;pkv=e[0];pki=0;cur=None
s=pd.Series(dd.values,index=DAYS); 
ep=[]; inn=False
for i,v in enumerate(s.values):
    if v<0 and not inn: inn=True; st=i
    if v==0 and inn:
        inn=False; seg=s.iloc[st:i]; ep.append((seg.min(),DAYS[st-1],seg.idxmin(),DAYS[i]))
ep=sorted(ep)[:5]
for v,a,b,c in ep:
    print(f'DD {v/1e4:6.0f}万 ピーク{a.date()} 底{b.date()} 回復{c.date()} 期間{(c-a).days}日 含み益の変化{(G[b]-G[a])/1e4:+.0f}万 実現{x.loc[a:b].iloc[1:].sum()/1e4:+.0f}万')
