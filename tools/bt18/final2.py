exec(open('/home/claude/bt18/corp2.py').read().split("rc('法人 今')")[0])
YRS=[str(v) for v in range(2008,2027)]
def ctax(g): return 0 if g<=0 else min(g,8e6)*0.25+max(g-8e6,0)*0.34
def SPfn():
    S={}
    for k,v in A.items():
        if k=='GD': v=prep('GD',G)
        if k=='RB': v=prep('RB',RB5)
        m=np.ones(len(v)); cx=np.ones(len(v)); b=BASE(k,v)
        if 'mult' in b: m=m*b['mult']
        e_=RBX(k,v)
        if 'capx' in e_: cx=e_['capx']
        S[k]=v.assign(mult=m,capx=cx)
    S['TM']=TM.assign(mult=1.0,capx=1.0,tv20=np.inf); return S
SP=SFIN=SPfn(); useP=list(PUSE)+['TM']; unP=dict(UN,TM=0.10)
SC={k:v.assign(mult=1.0) for k,v in A.items()}; SC['新高値']=NHc.assign(mult=1.0); SC['RB']=prep('RB',RB5).assign(mult=1.0); SC['TM']=TM.assign(mult=1.0,tv20=np.inf)
useC=['IR','IPO','新高値','KR','RB','TM']; unC=dict(CU,TM=0.10)
r,t,y=sim(SP,1.5e7,useP,unP,mx={'TM':1},lev=1.3,cap_per=3e6,short=SH0); pickle.dump((r,t,y),open(D18+'final2_personal.pkl','wb')); print('個人',r)
r2,t2,y2=sim(SC,5e7,useC,unC,mx={'TM':1},liq=0.05); pickle.dump((r2,t2,y2),open(D18+'final2_corp.pkl','wb')); print('法人',r2)
out={}
E=1.5e7; rows=[]; carry=0
for y_ in YRS:
    _,_,yy=sim(SP,E,useP,unP,mx={'TM':1},lev=1.3,cap_per=3e6,short=SH0); g=yy.get(y_,0); base=g+carry; tx=max(base,0)*0.20315; carry=min(base,0)
    rows.append((y_,E,g,tx,E+g-tx)); E+=g-tx
out['個人']=rows; print('個人複利',round(E/1e4))
E=5e7; rows=[]; carry=0
for y_ in YRS:
    _,_,yy=sim(SC,E,useC,unC,mx={'TM':1},liq=0.05); g=yy.get(y_,0); base=g+carry; tx=ctax(base); carry=min(base,0)
    rows.append((y_,E,g,tx,E+g-tx)); E+=g-tx
out['法人']=rows; print('法人複利',round(E/1e4))
pickle.dump(out,open(D18+'comp18.pkl','wb'))
