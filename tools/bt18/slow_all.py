import pickle,numpy as np,pandas as pd
P=pickle.load(open('/home/claude/jqp/prices.pkl','rb'))
S=pickle.load(open('/home/claude/pre/S21.pkl','rb'))
_ns={}; exec(open('/home/claude/bt18/methods.py').read(),_ns)
def _patch(base,new):
    k=['code','signal']; return base.drop(columns=['ret','exit']).merge(new[k+['ret','exit']],on=k,how='left')
S['IPO']=_patch(S['IPO'],_ns['ipo'](stop=0.15,tp=0.30))
rows=[]
for side in ('新高値','IPO','IR','RB'):
    for r in S[side].itertuples():
        df=P.get(str(r.code))
        if df is None or pd.isna(r.ret): continue
        try: i=df.index.get_loc(pd.Timestamp(r.entry)); j=df.index.get_loc(pd.Timestamp(r.exit))
        except KeyError: continue
        o=df.Open.to_numpy(float); c=df.Close.to_numpy(float); pE=o[i]
        if not pE>0: continue
        rows.append(dict(side=side,code=r.code,signal=r.signal,entry=r.entry,ret=r.ret,days=j-i,path=(c[i:j+1]/pE-1).astype('float32'),opath=(o[i:min(j+2,len(o))]/pE-1).astype('float32')))
A=pd.DataFrame(rows); A.to_pickle('allpaths.pkl')
for side,T in A.groupby('side',sort=False):
    print(f'\n####### {side} {len(T)}件 1回{T.ret.mean()*100:+.2f}% 平均{T.days.mean():.1f}日（中央{T.days.median():.0f}） 1日{T.ret.sum()/T.days.sum()*100:+.3f}%')
    for N in (5,10,15,20,30,40):
        X=T[T.days>N+1].copy()
        if len(X)<30: continue
        X['rN']=X.path.apply(lambda p:p[N]); X['oN']=X.opath.apply(lambda p:p[N+1])
        X['rem']=(1+X.ret)/(1+X.oN)-1; X['rd']=X.days-N-1
        X['b']=pd.cut(X.rN,[-1,-0.05,0,0.05,0.10,0.2,9])
        g=X.groupby('b',observed=True).agg(n=('rem','size'),rem=('rem','mean'),d=('rd','mean'))
        line=' / '.join(f'{str(b)}:{int(r.n)}件 {r.rem*100:+.2f}%({r.d:.0f}日)' for b,r in g.iterrows())
        print(f' {N}日目 まだ持つ{len(X)}件 このあと平均{X.rem.mean()*100:+.2f}%（{X.rd.mean():.0f}日・1日{X.rem.sum()/X.rd.sum()*100:+.3f}%）| {line}')
