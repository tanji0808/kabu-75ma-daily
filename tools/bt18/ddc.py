exec(open('/home/claude/bt18/ddt2.py').read().split("print('=====')")[0].replace("S1=RBrule(","S1=None and RBrule("))
for k in SC: SC[k]['n200']=prior(n200,SC[k].signal,1); SC[k]['t20x']=prior(TPX/TPX.shift(20)-1,SC[k].signal,0)
def cc(rbc,rule=True):
    S=dict(SC)
    if rule: S['RB']=SC['RB'].assign(mult=np.where((SC['RB'].n200<0)&(SC['RB'].t20x>-0.03),0.0,1.0))
    r,t,y=sim2(S,5e7,useC,unC,liq=0.05,side_cap={'RB':rbc} if rbc else None)
    neg={k:int(round(v/1e4)) for k,v in y.items() if v<0}
    print(f'法人 RB規則{rule} RB合計{rbc}',r,'負けた年',neg,flush=True); [print('    ',e) for e in eps(t,5e7)]
cc(None,False); cc(None,True)
for c in (0.2,0.25,0.3,0.4): cc(c,True)
