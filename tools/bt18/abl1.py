exec(open('/home/claude/bt18/ai2.py').read().split("if __name__")[0])
N=pd.read_pickle('nh_full.pkl')
base=(N.rev!=-1)&(N.rs_pct>=50)&(N.ss<4)&(~N.alert)&N.f1_a20_t20_ret.notna()&(N.nb30<=430)&N.spx_up
X=S['新高値']; print('今',len(X), '再現', ((N.sc>=60)&base).sum())
key=X.set_index(['code','signal'])[['mult','capx']]
def mkNH(m):
    x=N[m&base]; rr=x.f1_a20_t20_ret; rr=rr/100 if rr.abs().max()>3 else rr
    d=pd.DataFrame(dict(code=x.code,signal=x.signal,entry=x.entry,exit=x.f1_a20_t20_exit,ret=rr,prio=x.sc,side='新高値',cost=0.002,tv20=x.tv20*1e8))
    k=key.reindex(pd.MultiIndex.from_arrays([d.code,d.signal]))
    return d.assign(mult=k.mult.fillna(1).values,capx=k.capx.fillna(1).values)
