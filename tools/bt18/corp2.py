exec(open('/home/claude/bt18/var12.py').read().split("run9('新（")[0])
exec(open('/home/claude/bt18/corp18.py').read().split("def runcorp")[0].split("exec(open")[0]) if False else None
N=pd.read_pickle(D18+'nh_full.pkl'); T=pd.read_csv('/home/claude/k18/backtest/nh_trail_freq.csv.gz',dtype={'code':str})
N=N.merge(T[['code','signal','f21_a25_t20_ret','f21_a25_t20_exit']],on=['code','signal'],how='left')
m=(N.sc>=60)&(N.rev!=-1)&(N.rs_pct>=50)&(N.ss<4)&(~N.alert)&N.f21_a25_t20_ret.notna()&(N.nb30<=430)&N.spx_up
x=N[m]; rr=x.f21_a25_t20_ret; rr=rr/100 if rr.abs().max()>3 else rr
NHc=pd.DataFrame(dict(code=x.code,signal=x.signal,entry=x.entry,exit=x.f21_a25_t20_exit,ret=rr,prio=x.sc,side='新高値',cost=0.002,tv20=x.tv20*1e8))
CU={'IR':0.05,'IPO':0.05,'新高値':0.04,'KR':0.20,'RB':0.09}
def rc(name,rbsrc=None,tm=None):
    S={k:v.assign(mult=1.0) for k,v in A.items()}; S['新高値']=NHc.assign(mult=1.0)
    if rbsrc is not None: S['RB']=prep('RB',rbsrc).assign(mult=1.0)
    use=['IR','IPO','新高値','KR','RB']; un=dict(CU)
    if tm: S['TM']=TM.assign(mult=1.0,tv20=np.inf); use.append('TM'); un['TM']=tm
    r,t,y=sim(S,5e7,use,un,mx={'TM':1},liq=0.05)
    print(f'{name:28s}',{a:r[a] for a in ('計','落込','期1_08_13','期2_14_19','期3_20_26','負け年','最悪年')},flush=True); return r,t,y
rc('法人 今')
rc('法人 月末月初10%',tm=0.1)
rc('法人 RB5日',rbsrc=RB5)
rc('法人 RB5日＋月末月初10%',rbsrc=RB5,tm=0.1)
