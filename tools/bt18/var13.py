exec(open('/home/claude/bt18/final2.py').read().split("r,t,y=sim(SP,1.5e7")[0])
def go(name,S,sh=None):
    r,t,y=sim(S,1.5e7,useP,unP,mx={'TM':1},lev=1.3,cap_per=3e6,short=SH0 if sh is None else sh)
    print(f'{name:30s}',{a:r[a] for a in ('計','落込','期1_08_13','期2_14_19','期3_20_26','負け年','最悪年')},flush=True); return r
go('新ルール',SP)
N=pd.read_pickle(D18+'nh_full.pkl'); T=pd.read_csv('/home/claude/k18/backtest/nh_trail_freq.csv.gz',dtype={'code':str})
cols=sorted(set(c[:-4] for c in T.columns if c.endswith('_ret')))
print(cols)
for c in ['f1_a20_t15','f1_a25_t20','f1_a20_t25' if 'f1_a20_t25_ret' in T else 'f1_a25_t15','f5_a20_t20','f21_a25_t20','f1_a15_t20' if 'f1_a15_t20_ret' in T else 'f5_a25_t20']:
    if c+'_ret' not in T: continue
    M=N.drop(columns=[x for x in N.columns if x.startswith('f1_a20_t20')]).merge(T[['code','signal',c+'_ret',c+'_exit']],on=['code','signal'],how='left')
    m=(M.sc>=60)&(M.rev!=-1)&(M.rs_pct>=50)&(M.ss<4)&(~M.alert)&M[c+'_ret'].notna()&(M.nb30<=430)&M.spx_up
    x=M[m]; rr=x[c+'_ret']; rr=rr/100 if rr.abs().max()>3 else rr
    S2=dict(SP); S2['新高値']=pd.DataFrame(dict(code=x.code,signal=x.signal,entry=x.entry,exit=x[c+'_exit'],ret=rr,prio=x.sc,side='新高値',cost=0.002,tv20=x.tv20*1e8,mult=1.0,capx=1.0))
    go('新高値 '+c,S2)
# 権利取り前の日数
exec(open('/home/claude/bt18/methods.py').read().split("# ---------- リバウンド")[0].replace("exec(open('/home/claude/bt18/base.py').read())",""),globals()) if False else None
