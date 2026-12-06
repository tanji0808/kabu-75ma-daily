exec(open("/home/claude/bt18/comp_mtm.py").read().split("\nYRS=")[0])
IX=pd.read_pickle('IX.pkl'); Cc=1.5e7
S,sh=CF['休む']
def usof(t):
    us=pd.Series(0.0,index=DAYS); DV=DAYS.values
    for q in t[t.side!='空売り'].itertuples():
        i=np.searchsorted(DV,np.datetime64(q.entry)); j=np.searchsorted(DV,np.datetime64(q.exit)); us.iloc[i:max(j,i+1)]+=q.amt
    return us
R=IX.pct_change(fill_method=None).reindex(DAYS)['0070']
def st(nm,x,a0):
    x=x[x.index>=a0]; eq=x.cumsum(); a=(eq-eq.cummax()).min(); ys=sorted(set(x.index.year))
    w=np.array([(lambda e:(e-e.cummax()).min())(x[x.index.year==y].cumsum()) for y in ys])/Cc*100
    print(f'  {nm:22s} 年平均{x.sum()/Cc*100/len(ys):5.1f}% 落込{a/Cc*100:5.1f}% 年内最悪{w.min():5.1f}% 15%超{(w<-15).sum()}年 10%超{(w<-10).sum()}年',flush=True)
for lv in (1.3,1.0,0.8,0.65):
    r,t,yy=sim2(S,Cc,useP,unP,lev=lv,cap_per=3e6,short=sh,side_cap={'RB':0.30,'GD':0.40})
    d=mtm(t,Cc); us=usof(t); hp=-(0.5*us.shift(1)*R).fillna(0)
    print(f'信用{lv}倍')
    st('ヘッジなし 2017〜',d,'2017-01-01'); st('グロース50%売り 2017〜',d+hp,'2017-01-01')
