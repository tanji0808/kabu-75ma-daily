"""2026-12-19：新高値・IPO・IRの「ダラダラ切り」を ai3.py の基準（v21）で比べる"""
import sys,pickle
MODE=sys.argv[1]; sys.argv=['x','0']
src=open('/home/claude/bt18/ai3.py').read().split("grp=sys.argv[1]")[0]
exec(src)
_ns={}; exec(open('/home/claude/bt18/methods.py').read(),_ns)
def _patch(base,new):
    k=['code','signal']; return base.drop(columns=['ret','exit']).merge(new[k+['ret','exit']],on=k,how='left')
S['IPO']=_patch(S['IPO'],_ns['ipo'](stop=0.15,tp=0.30)); S['GD']=_patch(S['GD'],_ns['gd'](tp=None,stop=0.15)[0])
PP=pickle.load(open('/home/claude/jqp/prices.pkl','rb'))
def cut(side,N,th):
    d=S[side].copy(); n=0
    for ix,r in d.iterrows():
        df=PP.get(str(r.code))
        if df is None or pd.isna(r.ret): continue
        try: i=df.index.get_loc(pd.Timestamp(r.entry)); j=df.index.get_loc(pd.Timestamp(r.exit))
        except KeyError: continue
        if j-i<=N+1: continue
        o=df.Open.to_numpy(float); c=df.Close.to_numpy(float); pE=o[i]
        if not pE>0: continue
        if c[i+N]/pE-1<th and o[i+N+1]>0:
            d.at[ix,'ret']=o[i+N+1]/pE-1; d.at[ix,'exit']=df.index[i+N+1].strftime('%Y-%m-%d') if isinstance(r.exit,str) else df.index[i+N+1]; n+=1
    print(f'  {side} {N}日目で{th*100:+.0f}%未満を切る：{n}件')
    return d
V={'1':[('新高値',20,0.0)],'2':[('新高値',30,0.0)],'3':[('新高値',30,0.05)],'4':[('新高値',15,0.0)],
   '5':[('IPO',20,0.0)],'6':[('IR',20,0.0)],'7':[('IPO',30,0.0)],'8':[('IR',30,0.0)]}
if MODE=='0': ev('今（v21）')
else:
    for side,N,th in V[MODE]: S[side]=cut(side,N,th)
    ev(' / '.join(f'{s} {N}日で{th*100:+.0f}%未満を切る' for s,N,th in V[MODE]))
