exec(open('/home/claude/bt18/corp18.py').read().split("runcorp('法人 増額なし'")[0])
YRS=[str(v) for v in range(2008,2027)]
def ctax(g): return 0 if g<=0 else min(g,8e6)*0.25+max(g-8e6,0)*0.34
SP={}
for k,v in A.items():
    m=np.ones(len(v)); cx=np.ones(len(v))
    if k=='RB': m=np.where(v.vix>=20,2.0,1.0); cx=np.where((v.mpl<=-10).values,2.0,1.0)
    if k=='GD': m=np.where(v.t60<=-0.25,0.0,1.0)
    SP[k]=v.assign(mult=m,capx=cx)
SCp={k:v.assign(mult=1.0) for k,v in AC.items()}
out={}
E=1.5e7; rows=[]; carry=0
for y_ in YRS:
    r,t,yy=sim(SP,E,PUSE,UN,lev=1.3,cap_per=3e6,short=SH0); g=yy.get(y_,0)
    base=g+carry; tx=max(base,0)*0.20315; carry=min(base,0) if base<0 else 0   # 損失は3年繰り越せる（簡単のため翌年に）
    rows.append((y_,E,g,tx,E+g-tx)); E+=g-tx; print('個人',y_,round(E/1e4),flush=True)
out['個人']=rows
E=5e7; rows=[]; carry=0
for y_ in YRS:
    r,t,yy=sim(SCp,E,['IR','IPO','新高値','KR','RB'],CU,liq=0.05); g=yy.get(y_,0)
    base=g+carry; tx=ctax(base); carry=min(base,0)
    rows.append((y_,E,g,tx,E+g-tx)); E+=g-tx; print('法人',y_,round(E/1e4),flush=True)
out['法人']=rows
pickle.dump(out,open(D18+'comp18.pkl','wb'))
r,t,y=sim(SP,1.5e7,PUSE,UN,lev=1.3,cap_per=3e6,short=SH0); pickle.dump((r,t,y),open(D18+'final_personal.pkl','wb')); print('個人',r)
r,t,y=sim(SCp,5e7,['IR','IPO','新高値','KR','RB'],CU,liq=0.05); pickle.dump((r,t,y),open(D18+'final_corp.pkl','wb')); print('法人',r)
