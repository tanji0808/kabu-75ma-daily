exec(open('/home/claude/bt18/ddc.py').read().split("cc(None,False)")[0])
SPx=dict(SP)
SPx['RB']=SP['RB'].assign(mult=np.where((SP['RB'].n200<0)&(SP['RB'].t20x>-0.03),0.0,SP['RB'].mult))
SPx['GD']=SP['GD'].assign(mult=np.where(SP['GD'].n200<=-0.20,0.0,SP['GD'].mult))
SCx=dict(SC); SCx['RB']=SC['RB'].assign(mult=np.where((SC['RB'].n200<0)&(SC['RB'].t20x>-0.03),0.0,1.0))
capP={'RB':0.30,'GD':0.40}; capC={'RB':0.40}
r,t,y=sim2(SPx,1.5e7,useP,unP,lev=1.3,cap_per=3e6,short=SH0,side_cap=capP); pickle.dump((r,t,y),open(D18+'final3_personal.pkl','wb')); print('個人',r,{k:int(round(v/1e4)) for k,v in y.items()})
r2,t2,y2=sim2(SCx,5e7,useC,unC,liq=0.05,side_cap=capC); pickle.dump((r2,t2,y2),open(D18+'final3_corp.pkl','wb')); print('法人',r2,{k:int(round(v/1e4)) for k,v in y2.items()})
YRS=[str(v) for v in range(2008,2027)]
def ctax(g): return 0 if g<=0 else min(g,8e6)*0.25+max(g-8e6,0)*0.34
out={}
E=1.5e7; rows=[]; carry=0
for y_ in YRS:
    _,_,yy=sim2(SPx,E,useP,unP,lev=1.3,cap_per=3e6,short=SH0,side_cap=capP); g=yy.get(y_,0); base=g+carry; tx=max(base,0)*0.20315; carry=min(base,0)
    rows.append((y_,E,g,tx,E+g-tx)); E+=g-tx
out['個人']=rows; print('個人複利',round(E/1e4))
E=5e7; rows=[]; carry=0
for y_ in YRS:
    _,_,yy=sim2(SCx,E,useC,unC,liq=0.05,side_cap=capC); g=yy.get(y_,0); base=g+carry; tx=ctax(base); carry=min(base,0)
    rows.append((y_,E,g,tx,E+g-tx)); E+=g-tx
out['法人']=rows; print('法人複利',round(E/1e4))
pickle.dump(out,open(D18+'comp18.pkl','wb'))
