exec(open('/home/claude/bt18/var4.py').read().split("runc('土台'")[0])
N=pd.read_pickle(D18+'nh_full.pkl'); T=pd.read_csv('/home/claude/k18/backtest/nh_trail_freq.csv.gz',dtype={'code':str})
N=N.merge(T[['code','signal','f21_a25_t20_ret','f21_a25_t20_exit']],on=['code','signal'],how='left')
m=(N.sc>=60)&(N.rev!=-1)&(N.rs_pct>=50)&(N.ss<4)&(~N.alert)&N.f21_a25_t20_ret.notna()&(N.nb30<=430)&N.spx_up
x=N[m]; rr=x.f21_a25_t20_ret; rr=rr/100 if rr.abs().max()>3 else rr
AC=dict(A); AC['新高値']=pd.DataFrame(dict(code=x.code,signal=x.signal,entry=x.entry,exit=x.f21_a25_t20_exit,ret=rr,prio=x.sc,side='新高値',cost=0.002,tv20=x.tv20*1e8))
CU={'IR':0.05,'IPO':0.05,'新高値':0.04,'KR':0.20,'RB':0.09}
def runcorp(name,rb=1.0):
    S={k:v.assign(mult=np.where(v.vix>=20,rb,1.0) if k=='RB' else 1.0) if 'vix' in v else v.assign(mult=1.0) for k,v in AC.items()}
    r,t,y=sim(S,5e7,['IR','IPO','新高値','KR','RB'],CU,liq=0.05)
    print(f'{name:30s}',{a:r[a] for a in ('計','年平均','落込','期1_08_13','期2_14_19','期3_20_26','負け年','最悪年','RB','IR','新高値','IPO')},flush=True); return r,t,y
runcorp('法人 増額なし',1.0)
for rb in (1.5,2.0):
    r,t,y=runcorp(f'法人 VIX20以上でRB×{rb}',rb)
    if rb==1.5: pickle.dump((r,t,y),open(D18+'corp18.pkl','wb')); print((y/1e4).round().to_string())
