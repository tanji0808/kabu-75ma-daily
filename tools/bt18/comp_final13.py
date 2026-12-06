exec(open("/home/claude/bt18/comp_mtm.py").read().split("\nYRS=")[0])
IX=pd.read_pickle('IX.pkl'); R=IX.pct_change(fill_method=None).reindex(DAYS)['0070']
S,sh=CF['休む']
def usof(t):
    us=pd.Series(0.0,index=DAYS); DV=DAYS.values
    for q in t[t.side!='空売り'].itertuples():
        i=np.searchsorted(DV,np.datetime64(q.entry)); j=np.searchsorted(DV,np.datetime64(q.exit)); us.iloc[i:max(j,i+1)]+=q.amt
    return us
E=1.5e7; carry=0; rows=[]
for y_ in range(2008,2027):
    _,t,yy=sim2(S,E,useP,unP,lev=1.3,cap_per=3e6,short=sh,side_cap={'RB':0.30,'GD':0.40})
    t=t[pd.to_datetime(t.exit).dt.year==y_]
    d=mtm(t,E); us=usof(t)
    hp=-(0.5*us.shift(1)*R).fillna(0); hp[hp.index<'2016-07-19']=0
    hp-= (0.5*us.shift(1)).fillna(0)*0.0002*(hp.index>='2016-07-19')  # 売買・ロール費用 目安
    x=(d+hp)[(d.index.year==y_)]; e=x.cumsum(); ddy=(e-e.cummax()).min()
    g=yy.get(str(y_),0)+hp[hp.index.year==y_].sum(); base=g+carry; tx=max(base,0)*0.20315; carry=min(base,0)
    rows.append(dict(年=y_,元手=E,利益=g,うち先物=hp[hp.index.year==y_].sum(),含み損=ddy)); E+=g-tx
    print(y_,round(E/1e4),flush=True)
pd.DataFrame(rows).to_pickle('comp_final13.pkl')
