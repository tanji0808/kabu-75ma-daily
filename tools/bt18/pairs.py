import pickle,pandas as pd,numpy as np,sys
PX=pickle.load(open('/home/claude/jqp/prices.pkl','rb'))
TPX=pd.read_csv('/home/claude/k18/data/jq/topix.csv.gz',index_col='Date',parse_dates=True).C
D=TPX.index[TPX.index>='2006-12-01']
H=pd.read_csv('/home/claude/k18/data/jq/master_history.csv.gz',dtype=str,usecols=['Date','Code','S33','Mrgn'])
H['code']=H.Code.str[:4]; H['Date']=pd.to_datetime(H.Date)
codes=[k for k,v in PX.items() if k[:4].isdigit() and len(v)>260]
C=pd.DataFrame({k:PX[k].Close for k in codes}).reindex(D)
O=pd.DataFrame({k:PX[k].Open for k in codes}).reindex(D)
TV=pd.DataFrame({k:PX[k].Close*PX[k].Volume for k in codes}).reindex(D).rolling(20).mean()
LC=np.log(C); R=LC.diff()
me=pd.Series(D.month,index=D); me=D[me.ne(me.shift(-1)).values]   # 月末
me=me[me>='2008-04-01']
def pairs_at(d,cth):
    snap=H[H.Date<=d]; sd=snap.Date.max(); s=snap[snap.Date==sd]; s=s[(s.Mrgn=='2')&(s.S33!='9999')].drop_duplicates('code')
    i=D.get_loc(d); out=[]
    if i<260: return out
    ok=[c for c in s.code if c in C.columns and TV[c].iloc[i]>=3e8 and C[c].iloc[i-251:i+1].notna().all()]
    sec=s.set_index('code').S33.reindex(ok)
    for sct,g in sec.groupby(sec):
        cs=list(g.index)
        if len(cs)<2: continue
        cr=R[cs].iloc[i-119:i+1].corr().values.copy(); np.fill_diagonal(cr,-1)
        used=set(); cand=[]
        for a in range(len(cs)):
            for b in range(a+1,len(cs)):
                if cr[a,b]>=cth: cand.append((cr[a,b],cs[a],cs[b]))
        for r_,a,b in sorted(cand,reverse=True):
            if a in used or b in used: continue
            used|={a,b}; out.append((a,b))
    return out
def run(cth=0.7,ez=2.0,xz=0.5,sz=3.0,hold=20,cost=0.002,leg=5e5,maxp=10):
    trades=[]; openp={}
    for k,d in enumerate(me[:-1]):
        nxt=me[k+1]; i0=D.get_loc(d); i1=D.get_loc(nxt)
        P=pairs_at(d,cth); par={}
        for a,b in P:
            y=LC[a].iloc[i0-251:i0+1].values; x_=LC[b].iloc[i0-251:i0+1].values
            beta,alpha=np.polyfit(x_,y,1)
            if not (0.2<beta<5): continue
            sp=y-alpha-beta*x_; par[(a,b)]=(alpha,beta,sp)
        for (a,b),(al,be,sp) in par.items():
            hist=list(sp[-60:])
            for i in range(i0+1,i1+1):
                s=LC[a].iloc[i]-al-be*LC[b].iloc[i]
                if s!=s: break
                mu=np.mean(hist[-60:]); sd=np.std(hist[-60:]); hist.append(s)
                if not sd>0: continue
                z=(s-mu)/sd
                key=(a,b)
                if key in openp:
                    e=openp[key]; age=i-e['i']
                    if abs(z)<=xz or abs(z)>=sz or age>=hold or i==len(D)-1:
                        j=min(i+1,len(D)-1)
                        ra=O[a].iloc[j]/e['pa']-1; rb=O[b].iloc[j]/e['pb']-1
                        if ra!=ra or rb!=rb: ra=C[a].iloc[i]/e['pa']-1; rb=C[b].iloc[i]/e['pb']-1
                        pnl=e['sg']*leg*(ra-rb)-2*leg*cost-leg*0.0115*(j-e['i'])/250
                        trades.append((D[e['i']],D[j],a,b,pnl,'stop' if abs(z)>=sz else ('time' if age>=hold else 'tp'))); del openp[key]
                elif len(openp)<maxp and abs(z)>=ez and abs(z)<sz and i+1<len(D):
                    pa=O[a].iloc[i+1]; pb=O[b].iloc[i+1]
                    if pa>0 and pb>0: openp[key]=dict(i=i+1,pa=pa,pb=pb,sg=-1 if z>0 else 1)
        # 月をまたぐ建玉は次の月のペアに無ければ月末で決済
        for key in list(openp):
            e=openp[key]; a,b=key
            ra=C[a].iloc[i1]/e['pa']-1; rb=C[b].iloc[i1]/e['pb']-1
            if ra==ra and rb==rb:
                pnl=e['sg']*leg*(ra-rb)-2*leg*cost-leg*0.0115*(i1-e['i'])/250
                trades.append((D[e['i']],D[i1],a,b,pnl,'month'))
            del openp[key]
    T=pd.DataFrame(trades,columns=['entry','exit','a','b','pnl','why'])
    return T
def rep(nm,T):
    y=T.groupby(T.exit.dt.year).pnl.sum()/1e4
    P=lambda a,b:round(T[(T.exit>=a)&(T.exit<b)].pnl.sum()/1e4)
    print(f'{nm:24s} 件{len(T):5d} 計{T.pnl.sum()/1e4:+6.0f}万 1回平均{T.pnl.mean()/1e4:+.2f}万 勝率{(T.pnl>0).mean()*100:.0f}% 期{P("2008","2014")}/{P("2014","2020")}/{P("2020","2027")} 2010:{y.get(2010,0):+.0f}万({(T.exit.dt.year==2010).sum()}件) 2012:{y.get(2012,0):+.0f}万({(T.exit.dt.year==2012).sum()}件) 損切り{(T.why=="stop").mean()*100:.0f}%',flush=True)
    return T
g=sys.argv[1] if len(sys.argv)>1 else 'a'
if g=='a':
    T=rep('基本 相関0.7 Z2.0',run()); T.to_pickle('pairs_base.pkl')
    rep('相関0.6',run(cth=0.6)); rep('相関0.8',run(cth=0.8))
if g=='b':
    rep('Z1.5',run(ez=1.5)); rep('Z2.5',run(ez=2.5)); rep('コスト0.4%',run(cost=0.004))
