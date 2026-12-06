exec(open('/home/claude/bt18/rb2516.py').read().split("R={}")[0])
for lq in (0.05,0.02):
    E=5e7; carry=0
    for y_ in range(2008,2027):
        _,t,yy=sim2(SCx,E,useC,unC,lev=1.0,liq=lq,side_cap={'RB':0.40})
        us=usof(t); amt=np.minimum(min(0.2*E,2e7),np.maximum(E-us,0)).shift(1).fillna(0)
        pos=pd.Series(0.0,index=DAYS).where(~ON,amt)*OK; hp=pos*r16-pos.diff().abs().fillna(0)*0.001
        g=yy.get(str(y_),0)+hp[DAYS.year==y_].sum(); base=g+carry; tx=ctax(base); carry=min(base,0); E+=g-tx
    print('法人 代金',lq,round(E/1e8,2),'億',flush=True)
