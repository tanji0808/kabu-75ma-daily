exec(open('/home/claude/bt18/rb2516.py').read().split("R={}")[0])
a=S['GD'].copy(); a=a[a.mult>0]; a['r']=a.ret-a.cost
V=pd.read_pickle('val.pkl')
f=[]
for q in a.itertuples():
    d=PX[q.code]; i=d.index.get_loc(pd.Timestamp(q.entry)); c=d.Close
    pc=c.iloc[i-1]; m25=c.iloc[i-25:i].mean()
    vv={}
    for k in ('PBR','DY','PREL'):
        M=V[k]; ix=M.index.searchsorted(pd.Timestamp(q.entry))-1
        vv[k]=M[q.code].iloc[ix] if q.code in M.columns and ix>=0 else np.nan
    f.append(dict(gap=d.Open.iloc[i]/pc-1,dev25=pc/m25-1,r5=pc/c.iloc[i-6]-1,r20=pc/c.iloc[i-21]-1,tv=q.tv20,**vv,
                  ndays=0))
F=pd.DataFrame(f,index=a.index); a=a.join(F)
# 同じ日に何銘柄出たか、その日の中での順位
a['n_day']=a.groupby('entry').code.transform('size'); a['rank_gap']=a.groupby('entry').gap.rank()   # 1=一番下げた
a.to_pickle('gd_feat.pkl')
a['y']=a.entry.str[:4]
def q5(col,lab):
    x=a.dropna(subset=[col]).copy(); x['q']=pd.qcut(x[col],5,labels=False,duplicates='drop')
    g=x.groupby('q').agg(n=('r','size'),lo=(col,'min'),hi=(col,'max'),avg=('r','mean'),win=('r',lambda s:(s>0).mean()))
    print(f'--- {lab}'); 
    for i,rw in g.iterrows():
        sub=x[x.q==i]; P=[sub[(sub.y>=p)&(sub.y<q_)].r.mean()*100 for p,q_ in (('2008','2014'),('2014','2020'),('2020','2027'))]
        print(f'Q {rw.lo:9.3f}〜{rw.hi:9.3f} {int(rw.n):5d}件 平均{rw.avg*100:+.2f}% 勝率{rw.win*100:.0f}% 3期間 '+'/'.join(f'{p:+.2f}' for p in P))
print('対象のシグナル',len(a),'1回平均',round(a.r.mean()*100,2))
for col,lab in (('gap','寄りの下げ幅（前日終値比）'),('dev25','前日終値の25日線乖離'),('r5','前日までの5日の値動き'),('r20','前日までの20日の値動き'),('tv','売買代金20日平均'),('PBR','PBR'),('DY','配当利回り'),('PREL','業種比PER'),('vix','VIX')):
    q5(col,lab)
