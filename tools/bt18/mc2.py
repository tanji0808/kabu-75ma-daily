exec(open("/home/claude/bt18/ddc3.py").read().split("rows=[]\nfor lev")[0])
exec(open('/home/claude/bt18/robust.py').read().split("OUT={}")[0].split("exec(open")[0]) if False else None
def daily(t,C):
    us=np.zeros(len(DAYS)); DV=DAYS.values
    for q in t[t.side!='空売り'].itertuples():
        i=np.searchsorted(DV,np.datetime64(q.entry)); j=np.searchsorted(DV,np.datetime64(q.exit)); us[i:max(j,i+1)]+=q.amt
    it=pd.Series(-np.maximum(us-C,0)*0.028/250,index=DAYS)
    d=t.groupby('exit').net.sum(); d.index=pd.to_datetime(d.index); d=d.reindex(DAYS,fill_value=0)+it; return d
def mc(t,C,lab):
    rng=np.random.default_rng(0); res=[]
    for k in range(200):
        tt=t[rng.random(len(t))>0.2]; d=daily(tt,C); eq=d.cumsum(); res.append(((eq-eq.cummax()).min()/1e4,d.sum()/1e4))
    R=np.array(res); print(lab,'落込 中央値',int(np.median(R[:,0])),'悪い方5%',int(np.quantile(R[:,0],0.05)),'最悪',int(R[:,0].min()),'／利益 中央値',int(np.median(R[:,1])))
# 個人A
SH_=SH0; SH0=SH_.assign(net=SH_.net*0.7,amt=SH_.amt*0.7)
r,t=P2(caps={'RB':0.30,'GD':0.4}); print('個人A',r); mc(t,1.5e7,'個人A')
SP['RB']=SP['RB'].assign(mult=np.where(SP['RB'].vix>=20,1.5,1.0))
r,t=P2(caps={'RB':0.25,'GD':0.4}); print('個人B',r); mc(t,1.5e7,'個人B')
SH0=SH_
r,t=C3({'RB':0.4,'新高値':0.3},0.6); print('法人',r); mc(t,5e7,'法人')
