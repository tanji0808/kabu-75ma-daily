exec(open('/home/claude/bt18/abl1.py').read())
import sys
S0=dict(S)
W=dict(pbr=('pbr',lambda v:v<1.07,20),rank=('rank',lambda v:v>=6,20),tpx=('tpx_new',lambda v:v==1,15),dy=('dy',lambda v:v>=2.3,10),
       per=('per_rel',lambda v:v<0.95,10),srv=('srv',lambda v:v<40.6,10),ds=('dsince',lambda v:v<=10,5),lsh=('lsh',lambda v:v>=0.36,5),low=('above_low',lambda v:v>=60,5))
def comp(k,f=None):
    col,g,w=W[k]; f=f or g; return f(N[col]).fillna(False).astype(float)*w
def run(nm,nh=None,ir=None,ipo=None,c=False):
    global S
    S=dict(S0)
    if nh is not None: S['新高値']=mkNH(nh)
    if ir is not None: S['IR']=ir
    if ipo is not None: S['IPO']=ipo
    ev(nm+f' [新高値{len(S["新高値"])}件]',comp=c)
grp=sys.argv[1]
if grp=='1':
    run('基準(再現)',nh=N.sc>=60)
    for k,(col,g,w) in W.items():
        run(f'×{k}を外す(合格{60*(100-w)/100:.0f}点)',nh=(N.sc-comp(k))>=60*(100-w)/100)
if grp=='2':
    for th in (55,65,70): run(f'合格点{th}',nh=N.sc>=th)
    R=[('pbr',lambda v:v<1.0,'PBR1.0'),('pbr',lambda v:v<1.1,'PBR1.1'),('dy',lambda v:v>=2.0,'配当2.0'),('dy',lambda v:v>=2.5,'配当2.5'),
       ('per',lambda v:v<1.0,'業種PER1.0'),('srv',lambda v:v<40,'空売り比率40'),('srv',lambda v:v<45,'空売り比率45'),('lsh',lambda v:v>=0.3,'買い残0.3'),('lsh',lambda v:v>=0.4,'買い残0.4')]
    for k,f,nm in R: run('丸め '+nm,nh=(N.sc-comp(k)+comp(k,f))>=60)
    allr=[(k,W[k][1]) for k in W]
    m=(N.sc-comp('pbr')+comp('pbr',lambda v:v<1.0)-comp('dy')+comp('dy',lambda v:v>=2.5)-comp('per')+comp('per',lambda v:v<1.0)-comp('srv')+comp('srv',lambda v:v<40)-comp('lsh')+comp('lsh',lambda v:v>=0.4))>=60
    run('丸め 全部まとめて',nh=m)
if grp=='3':
    IA=pd.read_pickle('ir_all.pkl'); IR=S0['IR']
    print('IR 全',len(IA),'cap<=700&om>=0.046',((IA.cap<=700)&(IA.om>=0.046)).sum(),'今',len(IR))
    run('IR 営業利益率5.0%',ir=IR[IR.om>=0.05]); run('IR 営業利益率4.0%以上は今と同じ(下限)',ir=IR)
    run('IR 時価総額500億以下',ir=IR[IR.cap<=500])
    IP=S0['IPO']; run('IPO 売買代金1.5億',ipo=IP[IP.tv20>=1.5e8]); run('IPO 売買代金2億',ipo=IP[IP.tv20>=2e8])
if grp=='4':
    for th in (0,40,50): run(f'合格点{th}',nh=N.sc>=th)
if grp=='5':
    m=(N.sc-comp('pbr')+comp('pbr',lambda v:v<1.0)-comp('dy')+comp('dy',lambda v:v>=2.5)-comp('per')+comp('per',lambda v:v<1.0)-comp('srv')+comp('srv',lambda v:v<40)-comp('lsh')+comp('lsh',lambda v:v>=0.4))
    run('今(複利)',nh=N.sc>=60,c=True)
    run('丸め全部(複利)',nh=m>=60,c=True)
    run('配当外す(複利)',nh=(N.sc-comp('dy'))>=54,c=True)
