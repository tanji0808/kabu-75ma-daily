import pickle,pandas as pd,numpy as np,sys
B=pickle.load(open('base_series.pkl','rb')); x,m,G=B['x'],B['m'],B['G']; DAYS=x.index
P=pd.read_pickle('n225put.pkl')
mac=pd.read_csv('/home/claude/k18/data/macro.csv.gz',index_col=0,parse_dates=True)
N=mac.n225.reindex(DAYS).ffill()
TPX=pd.read_csv('/home/claude/k18/data/jq/topix.csv.gz',index_col='Date',parse_dates=True).C
tp=TPX.reindex(DAYS).ffill(); tpa=TPX
rv=np.log(tpa).diff().rolling(20).std()*np.sqrt(250)
rvp=rv.rolling(756,min_periods=500).apply(lambda s:(s[:-1]<s[-1]).mean(),raw=True).reindex(DAYS)
below=(tpa<tpa.rolling(20).mean()).reindex(DAYS)
PX=P.set_index(['Date','CM','Strike']).px.sort_index()
byd={d:g.droplevel(0) for d,g in PX.groupby(level=0)}
def sqdate(cm):
    y,mo=map(int,cm.split('-')); d=pd.Timestamp(y,mo,1); fr=d+pd.Timedelta(days=(4-d.weekday())%7+7)
    while fr not in DAYS and fr>d: fr-=pd.Timedelta(days=1)
    return fr
def run(gth=0.10,vth=0.80,budget=0.0015,stop=0.05,slip=0.05,fee=0.0005,use_below=True):
    h=pd.Series(0.0,index=DAYS); pos=None; prem=0; n=0
    Dl=list(DAYS)
    for i in range(1,len(Dl)-1):
        d=Dl[i]
        if pos:
            cm,k1,k2,u,last,sq=pos
            if d>=sq:
                st=N[d]; val=max(k1-st,0)-max(k2-st,0); h[d]+=u*(val-last)*1000; pos=None
            else:
                q=byd.get(d)
                if q is not None and (cm,k1) in q.index and (cm,k2) in q.index:
                    p1,p2=q[(cm,k1)],q[(cm,k2)]
                    if p1==p1 and p2==p2:
                        val=p1-p2; h[d]+=u*(val-last)*1000; pos=(cm,k1,k2,u,val,sq)
        if pos is None:
            g=G.iloc[i-1]/1e7
            if g<gth: continue
            if use_below and not below.iloc[i-1]: continue
            if vth and not (rvp.iloc[i-1]>=vth): continue
            q=byd.get(d)
            if q is None: continue
            n0=N.iloc[i-1]
            cms=sorted({c for c,_ in q.index})
            cm=None
            for c in cms:
                sq=sqdate(c)
                if 28<= (sq-d).days <=60: cm=c; break
            if cm is None: continue
            ks=q.loc[cm].dropna()
            if len(ks)<2: continue
            k1=ks.index[np.argmin(abs(ks.index-n0*0.97))]; k2=ks.index[np.argmin(abs(ks.index-n0*0.90))]
            if k2>=k1: continue
            cost=ks[k1]-ks[k2]
            if not cost>0: continue
            paid=cost+slip*(ks[k1]+ks[k2])
            u=budget*1e7/(paid*1000)
            h[d]-=u*(paid-cost)*1000+u*paid*1000*fee*0  # スリッページ分
            h[d]-=u*1000*cost*0  # 価値はcost、評価はここから
            h[d]-=u*cost*1000; h[d]+=u*cost*1000  # 中立（記帳）
            prem+=u*paid*1000; n+=1
            pos=(cm,k1,k2,u,cost,sqdate(cm))
            h[d]-= u*cost*1000*0
            h[d]-= 0
            # 支払った額は「cost分の資産」に変わるので、損益はスリッページ分だけ。以後は日々の評価差で記帳
    return h,prem,n
def rep(nm,h,prem,n):
    xx=x+h; mm=m+h; eq=mm.cumsum(); dd=eq-eq.cummax(); y=xx.groupby(xx.index.year).sum()
    Pp=lambda a,b:round(xx[(xx.index>=a)&(xx.index<b)].sum()/1e4)
    yd=mm.groupby(mm.index.year).apply(lambda s:(s.cumsum()-s.cumsum().cummax()).min())
    print(f'{nm:34s} 単利{xx.sum()/1e4:6.0f} 含み込み最大{dd.min()/1e4:5.0f} 負{int((y<0).sum())} 期{Pp("2008","2014")}/{Pp("2014","2020")}/{Pp("2020","2027")} 保険損益{h.sum()/1e4:+5.0f} 払った保険料{prem/1e4:5.0f} 回数{n:3d} 年内最悪{yd.min()/1e4:5.0f} 14年{yd[2014]/1e4:5.0f} 08年{yd[2008]/1e4:5.0f}',flush=True)
rep('保険なし',pd.Series(0.0,index=DAYS),0,0)
for gth in (0.10,0.15,0.20):
    rep(f'含み益{int(gth*100)}% 20日線割れ ボラ80% 0.15%',*run(gth=gth))
rep('含み益10% 20日線割れのみ 0.15%',*run(vth=None))
rep('含み益10% 20日線割れ ボラ90% 0.15%',*run(vth=0.90))
for b in (0.005,0.01,0.02):
    rep(f'含み益10% 20日線割れ ボラ80% 保険料{b*100:.1f}%',*run(budget=b))
    rep(f'含み益10% 20日線割れのみ 保険料{b*100:.1f}%',*run(budget=b,vth=None))
