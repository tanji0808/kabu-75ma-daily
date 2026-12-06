exec(open('/home/claude/bt18/rb2516.py').read().split("R={}")[0])
C0=1e7; CAP=1e7
TV={};ATR={}
for k,df in PX.items():
    if len(df)<25: continue
    tr=pd.concat([df.High-df.Low,(df.High-df.Close.shift()).abs(),(df.Low-df.Close.shift()).abs()],axis=1).max(axis=1)
    TV[k]=(df.Close*df.Volume).rolling(20).mean().shift(1); ATR[k]=(tr/df.Close).rolling(20).mean().shift(1)
def lookup(D,code,d):
    s=D.get(code)
    if s is None: return np.nan
    try: return s.asof(pd.Timestamp(d))
    except Exception: return np.nan
def costadj(t):
    t=t.copy(); ow=[]
    for q in t.itertuples():
        tv=lookup(TV,q.code,q.entry); at=lookup(ATR,q.code,q.entry)
        if not(tv>0) or not(at==at): ow.append(0.001); continue
        ow.append(max(0.0008,0.0005+0.5*(abs(q.amt)/tv)*at))
    t['ow']=ow; t['net']=t.net-t.amt.abs()*(2*t.ow-0.002); return t
def rbfill(S):
    S=dict(S); v=S['RB']; keep=[]
    for q in v.itertuples():
        df=PX.get(q.code); ok=False
        if df is not None:
            try:
                cs=df.Close.loc[:pd.Timestamp(q.signal)].iloc[-1]; lo=df.Low.loc[pd.Timestamp(q.entry)]; ok=lo<=cs*0.965
            except Exception: ok=False
        keep.append(ok)
    S['RB']=v[np.array(keep)]; return S
def gapskip(S):
    S=dict(S)
    for k in ('新高値','IPO','IR'):
        v=S[k]; keep=[]
        for q in v.itertuples():
            df=PX.get(q.code); ok=True
            if df is not None:
                try:
                    cs=df.Close.loc[:pd.Timestamp(q.signal)].iloc[-1]; op=df.Open.loc[pd.Timestamp(q.entry)]; ok=op<cs*1.03
                except Exception: ok=True
            keep.append(ok)
        S[k]=v[np.array(keep)]
    return S
def run(nm,SS,cost):
    r,t,yy=sim2(SS,C0,useP,unP,lev=1.3,cap_per=CAP,liq=0.02,short=sh,side_cap={'RB':0.30,'GD':0.40})
    if cost: t=costadj(t)
    us=usof(t); pos=-(0.5*us).shift(1).fillna(0); pos=pos.where(~ON,min(0.2*C0,2e7))*OK
    hp=pos*r16-(-pos.clip(upper=0))*0.0115/250-pos.diff().abs().fillna(0)*0.001
    t2=t.copy(); t2['exit']=pd.to_datetime(t2.exit); d=t2.groupby('exit').net.sum().reindex(DAYS,fill_value=0)
    x=d+hp-np.maximum(us-C0,0)*0.028/250; eq=x.cumsum(); y=x.groupby(x.index.year).sum()
    P=lambda a,b:round(x[(x.index>=a)&(x.index<b)].sum()/1e4)
    bys=(t2.groupby('side').net.sum()/1e4).round().to_dict()
    print(f'{nm:30s} 計{x.sum()/1e4:7.0f} 落込{(eq-eq.cummax()).min()/1e4:5.0f} 負け年{int((y<0).sum())} 期{P("2008","2014")}/{P("2014","2020")}/{P("2020","2027")}',bys,flush=True)
    return t
t0=run('今（0.2%一律）',S,False)
import sys
#run('①コスト（売買代金×値動き）',S,True)
#run('②リバウンド−3.5%まで下げて約定',rbfill(S),False)
#run('③寄りで+3%以上は買わない',gapskip(S),False)
#run('①②③すべて',gapskip(rbfill(S)),True)
t=costadj(t0); print('片道コスト 中央値',round(t.ow.median()*100,3),'% 上位10%',round(t.ow.quantile(0.9)*100,3),'% 手法別平均',(t.groupby('side').ow.mean()*100).round(3).to_dict())
for rt in (0.004,0.006,0.01):
    tt=t0.copy(); tt['net']=tt.net-tt.amt.abs()*(rt-0.002)
    d=pd.to_datetime(tt.exit); x=tt.groupby(d).net.sum(); y=x.groupby(x.index.year).sum()
    print(f'往復{rt*100:.1f}%なら: 売買の損益 {x.sum()/1e4:,.0f}万（今の差 {-(tt.amt.abs().sum()*(rt-0.002))/1e4:,.0f}万） 負け年{int((y<0).sum())} 手法別', (tt.groupby("side").net.sum()/1e4).round().to_dict())
