exec(open('/home/claude/bt18/hedge.py').read().split("summ('今のルール',D0)")[0])
n=MAC.n225.dropna(); nma=n.rolling(200).mean(); nsl=nma/nma.shift(20)-1
REG2={'日経A（200日線の下＆下向き）':((n<nma)&(nsl<0)).astype(float),'日経C（200日線の下）':(n<nma).astype(float),'日経D（50日線<200日線）':(n.rolling(50).mean()<nma).astype(float)}
summ('今のルール',D0)
for nm,reg in REG2.items():
    bear=reg.reindex(DAYS).ffill().shift(1).fillna(0)
    print(nm,'2008年に弱気だった割合',round(bear[bear.index.year==2008].mean()*100),'%')
    for h in (0.3,0.5):
        hp=-h*1.5e7*bear*r1 - h*1.5e7*bear*0.025/250
        summ(f'{nm[:3]} TOPIX売り {int(h*100)}%',D0+hp)
# 空売りの枠を下げ相場で2倍
def shortpool2(bear_s,cap=1e7,mx=10,k=2.0):
    T=SC_.sort_values(['entry','score'],ascending=[True,False]); op=[];tk=[]
    for r in T.itertuples():
        b=bear_s.asof(pd.Timestamp(r.signal))==1
        c_,m_=(cap*k,mx*2) if b else (cap,mx)
        op=[q for q in op if q[1]>r.entry]
        if len(op)>=m_ or sum(q[2] for q in op)+r.lot>c_*1.0001 or any(q[0]==r.code for q in op): continue
        op.append((r.code,r.exit,r.lot)); tk.append(r._asdict())
    S2=pd.DataFrame(tk); S2['net']=S2.lot*S2.ret-S2.lot*0.002; S2['amt']=S2.lot; S2['side']='空売り'; return S2
for nm,reg in list(REG2.items())+[('いつも',pd.Series(1.0,index=DAYS))]:
    SH2=shortpool2(reg.reindex(DAYS).ffill().fillna(0) if nm!='いつも' else reg)
    r,t,y=sim(S_,1.5e7,PUSE,UN,lev=1.3,cap_per=3e6,short=SH2)
    print(f'空売りの枠2倍：{nm:20s}',{a:r[a] for a in ('計','落込','期1_08_13','期2_14_19','期3_20_26','負け年','最悪年','空売り')},[int(round(y.get(str(v),0)/1e4)) for v in range(2008,2013)],flush=True)
