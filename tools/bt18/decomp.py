import sys; sys.argv=["x","a"]; exec(open("/home/claude/bt18/lock.py").read().split("V={")[0])
B=pickle.load(open('base_series.pkl','rb')); t=B['t']; x=B['x']; m=B['m']; G=B['G']; us=B['us']
hp=base_hedge(us,1e7); it=-np.maximum(us-1e7,0)*0.028/250
def ushort(t):
    g=np.zeros(len(DAYS))
    for q in t[t.side=='空売り'].itertuples():
        i=DPOS.get(q.entry); j=DPOS.get(q.exit)
        if i is None or j is None or j<=i: continue
        c=carr(q.code); 
        if c is None: continue
        o=OPN[q.code][i]
        if not o>0: continue
        g[i:j]+=-q.amt*np.nan_to_num(c[i:j]/o-1)
    return pd.Series(g,index=DAYS)
GS=ushort(t)
t2=t.copy(); t2['exit']=pd.to_datetime(t2.exit)
RL=t2[t2.side!='空売り'].groupby('exit').net.sum().reindex(DAYS,fill_value=0)
RS=t2[t2.side=='空売り'].groupby('exit').net.sum().reindex(DAYS,fill_value=0)
eq=m.cumsum()
for a,b in (('2008-09-24','2009-03-12'),('2014-08-25','2014-12-17'),('2010-04-26','2011-03-15'),('2014-01-20','2014-02-14'),('2009-07-31','2009-10-02')):
    a=pd.Timestamp(a); b=pd.Timestamp(b); sl=slice(a+pd.Timedelta(days=1),b)
    tot=eq[b]-eq[a]
    c=dict(買いの含み益の変化=G[b]-G[a],買いの確定損益=RL[sl].sum(),空売りの含み損益の変化=GS[b]-GS[a],空売りの確定損益=RS[sl].sum(),信用金利=it[sl].sum(),ヘッジ2516=hp[sl].sum())
    res=tot-sum(c.values())
    print(a.date(),'→',b.date(),'全体',round(tot/1e4),' '.join(f'{k}{v/1e4:+.0f}' for k,v in c.items()),f'残り{res/1e4:+.0f}')
