exec(open("/home/claude/bt18/comp_mtm.py").read().split("\nYRS=")[0])
t0=pd.read_pickle('t_yasumu.pkl'); C=1.5e7
tp=PX['1306']; tc=tp.Close; DS=tc.index
m=pd.read_csv('/home/claude/k18/data/macro.csv.gz',index_col=0,parse_dates=True).ffill()
def stats(nm,t):
    d=mtm(t,C); eq=d.cumsum(); a=(eq-eq.cummax()).min()
    w=np.array([ (lambda e:(e-e.cummax()).min())(d[d.index.year==y].cumsum()) for y in range(2008,2027)])/C*100
    P=lambda x,y:round(d[(d.index>=x)&(d.index<y)].sum()/1e4)
    print(f'{nm:34s} 計{d.sum()/1e4:7.0f} 含み込み落込{a/1e4:5.0f}({a/C*100:5.1f}%) 年内最悪{w.min():5.1f}% 15%超{(w<-15).sum()}年 10%超{(w<-10).sum()}年 {P("2008","2014")}/{P("2014","2020")}/{P("2020","2027")}',flush=True)
def apply(shock_days,t0):
    # shock_days: 終値で判定した日 -> 翌日寄りで買いポジションを全部売る
    t=t0.copy(); sd=pd.DatetimeIndex(sorted(shock_days)); OPN={}
    ent=pd.to_datetime(t.entry); ex=pd.to_datetime(t.exit)
    for i,q in enumerate(t.itertuples()):
        if q.side=='空売り': continue
        k=sd[(sd>=ent.iloc[i])&(sd<ex.iloc[i])]
        if len(k)==0: continue
        j=np.searchsorted(DS,k[0],side='right')
        if j>=len(DS): continue
        nd=DS[j]; df=PX.get(q.code)
        if df is None or nd not in df.index or ent.iloc[i] not in df.index: continue
        o0=df.Open[ent.iloc[i]]; o1=df.Open[nd]
        if not(o0>0 and o1>0): continue
        if nd>=ex.iloc[i]: continue
        r=o1/o0-1; t.loc[t.index[i],'net']=q.amt*(r-0.002); t.loc[t.index[i],'exit']=nd.strftime('%Y-%m-%d')
    return t
t0=t0.reset_index(drop=True)
stats('休む（今）',t0)
r1=tc.pct_change(); r3=tc.pct_change(3)
for nm,days in [('TOPIX 1日-3%',r1[r1<=-0.03].index),('TOPIX 1日-4%',r1[r1<=-0.04].index),('TOPIX 3日-5%',r3[r3<=-0.05].index),('TOPIX 3日-7%',r3[r3<=-0.07].index)]:
    stats(nm+'で全部売る',apply(days,t0))
