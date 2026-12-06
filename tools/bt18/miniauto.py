exec(open('/home/claude/bt18/rb2516.py').read().split("R={}")[0])
use=[k for k in useP]; print(use, unP)
for nm,C in (('ミニ',1e6),('自動',3e6)):
    r,t,yy=sim2(S,C,use,unP,lev=1.0,cap_per=3e6,short=None,side_cap={'RB':0.30,'GD':0.40})
    us=usof(t); amt=np.minimum(0.2*C,np.maximum(C-us,0)).shift(1).fillna(0)
    pos=pd.Series(0.0,index=DAYS).where(~ON,amt)*OK
    hp=pos*r16-pos.diff().abs().fillna(0)*0.001
    t2=t.copy(); t2['exit']=pd.to_datetime(t2.exit); d=t2.groupby('exit').net.sum().reindex(DAYS,fill_value=0)
    for lab,x in (('なし',d),('2516あり',d+hp)):
        eq=x.cumsum(); y=x.groupby(x.index.year).sum()
        print(nm,lab,'計',round(x.sum()/1e4),'年平均',round(x.sum()/1e4/18.55,1),'落込',round((eq-eq.cummax()).min()/1e4),'負け年',int((y<0).sum()),'最悪年',round(y.min()/1e4))
    # 複利（税20.315%）
    E=C; carry=0
    for y_ in range(2008,2027):
        _,tt,yy2=sim2(S,E,use,unP,lev=1.0,cap_per=3e6,short=None,side_cap={'RB':0.30,'GD':0.40})
        us=usof(tt); amt=np.minimum(min(0.2*E,2e7),np.maximum(E-us,0)).shift(1).fillna(0)
        pos=pd.Series(0.0,index=DAYS).where(~ON,amt)*OK; hp=pos*r16-pos.diff().abs().fillna(0)*0.001
        g=yy2.get(str(y_),0)+hp[DAYS.year==y_].sum(); base=g+carry; tx=max(base,0)*0.20315; carry=min(base,0); E+=g-tx
    print(nm,'複利',round(E/1e4))
