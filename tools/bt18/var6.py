exec(open('/home/claude/bt18/var4.py').read().split("runc('土台'")[0])
F=pickle.load(open(D18+'feat_all.pkl','rb'))
sox20=MAC.sox.pct_change(20); spx20=MAC.spx.pct_change(20)
for k in A:
    if k in F:
        f=F[k]; cols=[c for c in ('smr','logpx','ad20','d52l','nhnl','lchg4') if c in f]
        A[k]=A[k].merge(f[['code','signal']+cols].drop_duplicates(['code','signal']),on=['code','signal'],how='left')
    A[k]['sox20']=prior(sox20,A[k].signal,1); A[k]['spx20']=prior(spx20,A[k].signal,1)
fs=F['空売り'][['code','signal','d52l','smr']].drop_duplicates(['code','signal'])
SCx=SC_.merge(fs,on=['code','signal'],how='left')
def shortpool3(m,cap=1e7,mx=10):
    T=SCx[m].sort_values(['entry','score'],ascending=[True,False]); op=[];tk=[]
    for r in T.itertuples():
        op=[q for q in op if q[1]>r.entry]
        if len(op)>=mx or sum(q[2] for q in op)+r.lot>cap*1.0001 or any(q[0]==r.code for q in op): continue
        op.append((r.code,r.exit,r.lot)); tk.append(r._asdict())
    S_=pd.DataFrame(tk); S_['net']=S_.lot*S_.ret-S_.lot*0.002; S_['amt']=S_.lot; S_['side']='空売り'; return S_
RBX=lambda k,d:{'capx':np.where((d.mpl<=-10).values,2.0,1.0)} if k=='RB' else {}
def run6(name,f=lambda k,d:{},sh=None):
    S={}
    for k,v in A.items():
        m=np.ones(len(v)); cx=np.ones(len(v)); b=BASE(k,v)
        if 'mult' in b: m=m*b['mult']
        e=RBX(k,v); 
        if 'capx' in e: cx=e['capx']
        e2=f(k,v)
        if 'mult' in e2: m=m*e2['mult']
        S[k]=v.assign(mult=m,capx=cx)
    r,t,y=sim(S,1.5e7,PUSE,UN,lev=1.3,cap_per=3e6,short=SH0 if sh is None else sh)
    print(f'{name:34s}',{a:r[a] for a in ('計','落込','期1_08_13','期2_14_19','期3_20_26','負け年','最悪年')},flush=True); return r
run6('土台')
for x in (-0.02,0.0,0.02,0.04):
    run6(f'RB SOX20日{x:+.0%}より上は見送り',lambda k,d,x=x:{'mult':np.where(d.sox20>x,0.0,1.0)} if k=='RB' else {})
for x in (-0.01,0.0,0.01):
    run6(f'RB S&P20日{x:+.0%}より上は見送り',lambda k,d,x=x:{'mult':np.where(d.spx20>x,0.0,1.0)} if k=='RB' else {})
for x in (-0.02,0.0):
    run6(f'RB 世界の株が上がっている時は見送り{x}',lambda k,d,x=x:{'mult':np.where((d.sox20>x)&(d.spx20>x)&(d.t20>x),0.0,1.0)} if k=='RB' else {})
for x in (2.0,2.7,3.5,5.0):
    run6(f'新高値 信用倍率{x}倍未満は見送り',lambda k,d,x=x:{'mult':np.where(d.smr<x,0.0,1.0)} if k=='新高値' else {})
for x in (0.3,0.6,1.0):
    run6(f'新高値 騰落20日{x}未満は見送り',lambda k,d,x=x:{'mult':np.where(d.ad20<x,0.0,1.0)} if k=='新高値' else {})
for x in (0.25,0.36,0.5):
    run6(f'空売り 52週安値から+{x:.0%}以上だけ',sh=shortpool3((SCx.d52l>=x).values))
