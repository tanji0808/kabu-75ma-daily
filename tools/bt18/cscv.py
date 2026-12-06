exec(open('/home/claude/bt18/abl2.py').read().split("grp=sys.argv[1]")[0])
import itertools
def yearly():
    r,t,yy=sim3(S,1e7,useP,unP,lev=1.3,cap_per=1e7,liq=0.02,short=sh,side_cap={'RB':0.30,'GD':0.40})
    us=usof(t); hp=hedge(us,1e7)
    t2=t.copy(); t2['exit']=pd.to_datetime(t2.exit); d=t2.groupby('exit').net.sum().reindex(DAYS,fill_value=0)
    x=d+hp-np.maximum(us-1e7,0)*0.028/250; return x.groupby(x.index.year).sum()
V={}
for th in (40,45,50,55,60,65,70,75): V[f'合格{th}']=N.sc>=th
for k in W: V[f'×{k}']=(N.sc-comp(k))>=60*(100-W[k][2])/100
Y={}
for nm,m in V.items():
    S=dict(S0); S['新高値']=mkNH(m); Y[nm]=yearly(); print(nm,round(Y[nm].sum()/1e4),flush=True)
Y=pd.DataFrame(Y); Y.to_pickle('cscv_y.pkl')
B=[(2008,2010),(2011,2013),(2014,2016),(2017,2019),(2020,2022),(2023,2026)]
blk=pd.DataFrame({i:Y.loc[a:b].sum() for i,(a,b) in enumerate(B)}).T
res=[]
for IS in itertools.combinations(range(6),3):
    OOS=[i for i in range(6) if i not in IS]
    best=blk.loc[list(IS)].sum().idxmax(); oos=blk.loc[OOS].sum()
    rk=oos.rank(pct=True)[best]; res.append((IS,best,rk,oos[best]/1e4,oos.median()/1e4))
R=pd.DataFrame(res,columns=['IS','best','oos_rank','oos_best','oos_median'])
print(R.to_string()); print('PBO(本番で中央値より下になる確率)',round((R.oos_rank<=0.5).mean()*100),'%')
print('「今(合格60)」の本番順位 平均',round(pd.Series([blk.loc[[i for i in range(6) if i not in IS]].sum().rank(pct=True)['合格60'] for IS in itertools.combinations(range(6),3)]).mean(),2))
