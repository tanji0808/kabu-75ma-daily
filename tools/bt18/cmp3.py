exec(open("/home/claude/bt18/mc2.py").read().split("# 個人A")[0])
mac=pd.read_csv('/home/claude/k18/data/macro.csv.gz',index_col=0,parse_dates=True).vix.shift(1)
def vx(d): return mac.reindex(pd.to_datetime(d.entry),method='ffill').values
K=('計','落込','期1_08_13','期2_14_19','期3_20_26','負け年','最悪年')
SH_=SH0
for v in (None,30,32):
    s=SH_ if v is None else SH_[~(vx(SH_)>=v)]
    SH0=s.assign(net=s.net*0.7,amt=s.amt*0.7)
    r,t=P2(caps={'RB':0.30,'GD':0.4}); print('A' if v is None else f'A+VIX{v}',{k:r[k] for k in K},flush=True)
    if v==30: mc(t,1.5e7,'A+VIX30'); t.to_pickle('cmpA30.pkl')
SH0=SH_
