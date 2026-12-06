exec(open("/home/claude/bt18/comp_mtm.py").read().split("\nYRS=")[0])
import glob
I=pd.concat([pd.read_csv(f) for f in sorted(glob.glob('/home/claude/jqb/indices__bars__daily__premium/*.csv.gz'))]); I['Date']=pd.to_datetime(I.Date)
IX=I.pivot_table(index='Date',columns='Code',values='C')
t0=pd.read_pickle('t_yasumu.pkl'); C=1.5e7
d=pd.read_pickle('book_mtm.pkl')
us=pd.Series(0.0,index=DAYS); DV=DAYS.values
for q in t0[t0.side!='空売り'].itertuples():
    i=np.searchsorted(DV,np.datetime64(q.entry)); j=np.searchsorted(DV,np.datetime64(q.exit)); us.iloc[i:max(j,i+1)]+=q.amt
R=IX.pct_change(fill_method=None).reindex(DAYS)
names={'0000':'TOPIX','002B':'中型400','002D':'小型','0070':'グロース250','002C':'TOPIX500'}
br=d/us.shift(0).replace(0,np.nan)
for c,n in names.items():
    x=pd.concat([br,R[c]],axis=1).dropna(); x=x[np.isfinite(x.iloc[:,0])]
    b=np.cov(x.iloc[:,0],x.iloc[:,1])[0,1]/x.iloc[:,1].var(); print(n,'相関',round(x.corr().iloc[0,1],2),'ベータ',round(b,2))
def stats(nm,dd_):
    eq=dd_.cumsum(); a=(eq-eq.cummax()).min()
    w=np.array([(lambda e:(e-e.cummax()).min())(dd_[dd_.index.year==y].cumsum()) for y in range(2008,2027)])/C*100
    P=lambda x,y:round(dd_[(dd_.index>=x)&(dd_.index<y)].sum()/1e4)
    print(f'{nm:30s} 計{dd_.sum()/1e4:7.0f} 含み込み落込{a/1e4:5.0f}({a/C*100:5.1f}%) 年内最悪{w.min():5.1f}% 15%超{(w<-15).sum()}年 10%超{(w<-10).sum()}年 {P("2008","2014")}/{P("2014","2020")}/{P("2020","2027")}',flush=True)
stats('休む（今）',d)
for c in ('0000','002D','0070'):
    for h in (0.3,0.5):
        hp=-(h*us.shift(1)*R[c]).fillna(0)  # 前日の持ち高に対して売り
        stats(f'{names[c]}を持ち高の{h:.0%}売る',d+hp)
IX.to_pickle('IX.pkl'); us.to_pickle('us.pkl')
