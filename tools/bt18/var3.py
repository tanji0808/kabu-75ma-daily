exec(open('/home/claude/bt18/common.py').read())
S0=load_src(); SHc=pd.read_pickle(D18+'short_cand.pkl')
A={k:add(stockf(v,strict=(k=='GD'))) for k,v in S0.items()}
for k in A:
    MKd=addm(S0[k],strict=(k=='GD')); A[k]['vix']=MKd.vix.values
SC_=add(stockf(SHc))
def shortpool(m,cap=1e7,mx=10):
    T=SC_[m].sort_values(['entry','score'],ascending=[True,False]); op=[];tk=[]
    for r in T.itertuples():
        op=[q for q in op if q[1]>r.entry]
        if len(op)>=mx or sum(q[2] for q in op)+r.lot>cap*1.0001 or any(q[0]==r.code for q in op): continue
        op.append((r.code,r.exit,r.lot)); tk.append(r._asdict())
    S_=pd.DataFrame(tk); S_['net']=S_.lot*S_.ret-S_.lot*0.002; S_['amt']=S_.lot; S_['side']='空売り'; return S_
SH0=shortpool(np.ones(len(SC_),bool))
BASE=lambda k,d:({'mult':np.where(d.vix>=20,2.0,1.0)} if k=='RB' else {'mult':np.where(d.t60<=-0.25,0.0,1.0)} if k=='GD' else {})
def run(name,extra=lambda k,d:{},sh=None):
    S={}
    for k,v in A.items():
        m=np.ones(len(v)); b=BASE(k,v); e=extra(k,v)
        if 'mult' in b: m=m*b['mult']
        if 'mult' in e: m=m*e['mult']
        S[k]=v.assign(mult=m)
    r,t,y=sim(S,1.5e7,PUSE,UN,lev=1.3,cap_per=3e6,short=SH0 if sh is None else sh)
    print(f'{name:36s}',{a:r[a] for a in ('計','落込','期1_08_13','期2_14_19','期3_20_26','負け年','最悪年','新高値','IR','空売り')},flush=True); return r,t,y
run('土台（RB VIX×2・GD t60見送り）')
for x in (12,15,20,25):
    run(f'新高値 PER{x}倍超は見送り',lambda k,d,x=x:{'mult':np.where(d.per>x,0.0,1.0)} if k=='新高値' else {})
    run(f'新高値 PER{x}倍超・赤字は見送り',lambda k,d,x=x:{'mult':np.where((d.per>x)|d.per.isna(),0.0,1.0)} if k=='新高値' else {})
for x in (1.0,1.26,1.5,2.0):
    run(f'空売り PBR{x}倍以上だけ',sh=shortpool((SC_.pbr>=x).values))
for x in (2,):
    run(f'空売り 割高点数{x}以上だけ',sh=shortpool((SC_.fs>=x).values))
for x in (200,300,500):
    run(f'IR 時価総額{x}億円以下',lambda k,d,x=x:{'mult':np.where(10**d.mcap/100>x,0.0,1.0)} if k=='IR' else {})
