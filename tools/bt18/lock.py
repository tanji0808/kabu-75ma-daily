exec(open('/home/claude/bt18/ai3.py').read().split("grp=sys.argv[1]")[0])
import sys
def ugain(t):
    g=np.zeros(len(DAYS))
    for q in t[t.side!='空売り'].itertuples():
        i=DPOS.get(q.entry); j=DPOS.get(q.exit)
        if i is None or j is None or j<=i: continue
        c=carr(q.code)
        if c is None: continue
        o=OPN[q.code][i]
        if not o>0: continue
        seg=c[i:j]/o-1; g[i:j]+=q.amt*np.nan_to_num(seg)
    return pd.Series(g,index=DAYS)
_usof=usof; LAST={}
def usof(t):
    LAST['t']=t; return _usof(t)
base_hedge=hedge
def mk(on_th,off_th,k):
    def h(us,E,hr_up=0.5,on=None,cash=0.0):
        hp=base_hedge(us,E,hr_up,on,cash)
        G=ugain(LAST['t'])/E; st=np.zeros(len(DAYS),bool); a=False; onv=ON0.values; gv=G.shift(1).fillna(0).values
        for i in range(len(DAYS)):
            if onv[i]: a=False
            elif not a and gv[i]>=on_th: a=True
            elif a and gv[i]<off_th: a=False
            st[i]=a
        add=-(k*E*G.shift(1).clip(lower=0)).where(pd.Series(st,index=DAYS),0)*OK
        return hp+add*r16-(-add)*0.0115/250-add.diff().abs().fillna(0)*0.001
    return h
grp=sys.argv[1]
V={'a':[(0.15,0.10,0.5),(0.20,0.10,0.5)],'b':[(0.15,0.10,1.0),(0.10,0.05,0.5)]}[grp]
for on_th,off_th,k in V:
    hedge=mk(on_th,off_th,k); ev(f'含み益{int(on_th*100)}%以上で含み益の{int(k*100)}%を2516売り（{int(off_th*100)}%未満で解除）')
