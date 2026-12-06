exec(open("/home/claude/bt18/comp_mtm.py").read().split("\nYRS=")[0])
IX=pd.read_pickle('IX.pkl')
r16=PX['2516'].Close.pct_change().reindex(DAYS); ri=IX['0070'].pct_change(fill_method=None).reindex(DAYS)
S,sh=CF['休む']
def usof(t):
    us=pd.Series(0.0,index=DAYS); DV=DAYS.values
    for q in t[t.side!='空売り'].itertuples():
        i=np.searchsorted(DV,np.datetime64(q.entry)); j=np.searchsorted(DV,np.datetime64(q.exit)); us.iloc[i:max(j,i+1)]+=q.amt
    return us
OUT={}
for mode in ('2516','proxy','none'):
    E=1.5e7; carry=0; rows=[]; TR=[]
    for y_ in range(2008,2027):
        _,t,yy=sim2(S,E,useP,unP,lev=1.3,cap_per=3e6,short=sh,side_cap={'RB':0.30,'GD':0.40})
        ty=t[pd.to_datetime(t.exit).dt.year==y_]
        d=mtm(ty,E); us=usof(t)
        h=(0.5*us.shift(1)).fillna(0)
        if mode=='2516': hp=(-(h*r16).fillna(0)-h*0.0115/250)*(DAYS>='2018-02-02')
        elif mode=='proxy': hp=-(h*ri).fillna(0)-h*0.0115/250
        else: hp=pd.Series(0.0,index=DAYS)
        hp=pd.Series(np.asarray(hp,dtype=float),index=DAYS)
        x=(d+hp)[DAYS.year==y_]; e=x.cumsum(); dd=(e-e.cummax()).min()
        hy=hp[DAYS.year==y_].sum(); g0=yy.get(str(y_),0); g=g0+hy
        base=g+carry; tx=max(base,0)*0.20315; carry=min(base,0)
        n=len(ty); win=(ty.net>0).mean() if n else np.nan
        cnt=ty.side.value_counts().to_dict()
        rows.append(dict(年=y_,元手=E,取引=n,勝率=win,本体=g0,ETF=hy,税=tx,利益=g,年末=E+g-tx,含み損=dd,平均売り=h[DAYS.year==y_].mean(),**{'n_'+k:v for k,v in cnt.items()}))
        TR.append(ty.assign(年=y_)); E+=g-tx
    OUT[mode]=(pd.DataFrame(rows).fillna(0),pd.concat(TR))
    print(mode,round(E/1e4),flush=True)
pickle.dump(OUT,open('final_2516.pkl','wb'))
