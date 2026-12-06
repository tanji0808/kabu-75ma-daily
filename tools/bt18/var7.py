exec(open('/home/claude/bt18/var6.py').read().split("run6('土台')")[0])
# 月末月初（TOPIX連動ETF）を権利取り前と同じように足す
PP_=pickle.load(open('/home/claude/jqp/prices.pkl','rb')); e=PP_['1306'].Close; e.index=e.index.strftime('%Y-%m-%d')
idx=list(e.index); rows=[]
from collections import defaultdict
bym=defaultdict(list)
for d_ in idx: bym[d_[:7]].append(d_)
ks=sorted(bym)
for i in range(len(ks)-1):
    g,g2=bym[ks[i]],bym[ks[i+1]]
    if len(g)<6 or len(g2)<4: continue
    b,s_=g[-5],g2[2]
    rows.append(dict(code='1306',signal=b,entry=b,exit=s_,ret=e[s_]/e[b]-1,prio=0,side='TM',cost=0.001))
TM=pd.DataFrame(rows); print('月末月初',len(TM),round(TM.ret.mean()*100,2))
ORDER=('GD','KR','TM','RB','IPO','新高値','IR')
def run7(name,unit_over={},use_tm=None,mx_over={}):
    S={}
    for k,v in A.items():
        m=np.ones(len(v)); cx=np.ones(len(v)); b=BASE(k,v)
        if 'mult' in b: m=m*b['mult']
        e_=RBX(k,v)
        if 'capx' in e_: cx=e_['capx']
        S[k]=v.assign(mult=m,capx=cx)
    use=list(PUSE); un=dict(UN,**unit_over)
    if use_tm: S['TM']=TM.assign(mult=1.0,capx=1.0,tv20=np.inf); use.append('TM'); un['TM']=use_tm
    r,t,y=sim(S,1.5e7,use,un,mx=dict({'TM':1},**mx_over),lev=1.3,cap_per=3e6,short=SH0)
    print(f'{name:30s}',{a:r[a] for a in ('計','落込','期1_08_13','期2_14_19','期3_20_26','負け年','最悪年')},flush=True); return r
run7('土台') if False else None
for u in (): run7(f'月末月初 資金の{u:.0%}',use_tm=u)
for k_,vals in ():#(('IR',(0.05,0.10)),('IPO',(0.05,0.10)),('新高値',(0.03,0.05)),('RB',(0.07,0.12)),('GD',(0.05,0.10)),('KR',(0.1,0.3))):
    pass

print('--- 組み合わせ')
def run8(name,tm=None,smr=None):
    S={}
    for k,v in A.items():
        m=np.ones(len(v)); cx=np.ones(len(v)); b=BASE(k,v)
        if 'mult' in b: m=m*b['mult']
        e_=RBX(k,v)
        if 'capx' in e_: cx=e_['capx']
        if k=='新高値' and smr: m=m*np.where(v.smr<smr,0.0,1.0)
        S[k]=v.assign(mult=m,capx=cx)
    use=list(PUSE); un=dict(UN)
    if tm: S['TM']=TM.assign(mult=1.0,capx=1.0,tv20=np.inf); use.append('TM'); un['TM']=tm
    r,t,y=sim(S,1.5e7,use,un,mx={'TM':1},lev=1.3,cap_per=3e6,short=SH0)
    print(f'{name:30s}',{a:r[a] for a in ('計','落込','期1_08_13','期2_14_19','期3_20_26','負け年','最悪年')},[int(round(y.get(str(v_),0)/1e4)) for v_ in range(2008,2013)],flush=True); return r,t,y
for tm in (0.07,0.1,0.15): run8(f'月末月初{tm:.0%}',tm=tm)
r,t,y=run8('月末月初10%＋新高値 信用倍率2倍以上',tm=0.1,smr=2.0)
