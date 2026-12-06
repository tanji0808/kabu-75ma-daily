exec(open('/home/claude/bt18/rb2516.py').read().split("R={}")[0])
def simple(who,short,buy):
    E=1.5e7 if who=='個人' else 5e7
    if who=='個人': r,t,yy=sim2(S,E,useP,unP,lev=1.3,cap_per=3e6,short=sh,side_cap={'RB':0.30,'GD':0.40})
    else: r,t,yy=sim2(SCx,E,useC,unC,lev=1.0,liq=0.05,side_cap={'RB':0.40})
    us=usof(t); pos=pd.Series(0.0,index=DAYS)
    if short: pos=-(0.5*us).shift(1).fillna(0)
    if buy:
        amt=min(0.2*E,2e7) if who=='個人' else np.minimum(min(0.2*E,2e7),np.maximum(E-us,0)).shift(1).fillna(0)
        pos=pos.where(~ON,amt)
    pos=pos*OK
    hp=pos*r16-(-pos.clip(upper=0))*0.0115/250-pos.diff().abs().fillna(0)*0.001
    t2=t.copy(); t2['exit']=pd.to_datetime(t2.exit)
    d=t2.groupby('exit').net.sum().reindex(DAYS,fill_value=0)
    us2=us.copy(); it=-np.maximum(us2-E,0)*0.028/250 if who=='個人' else 0
    x=d+hp+it; eq=x.cumsum(); dd=(eq-eq.cummax()).min()
    m=mtm(t,E)+hp; e2=m.cumsum(); dd2=(e2-e2.cummax()).min()
    y=x.groupby(x.index.year).sum()
    P=lambda a,b:round(x[(x.index>=a)&(x.index<b)].sum()/1e4)
    print(who,short,buy,'計',round(x.sum()/1e4),'年平均',round(x.sum()/1e4/18.55),'落込(決済)',round(dd/1e4),'落込(含み)',round(dd2/1e4),'期',P('2008','2014'),P('2014','2020'),P('2020','2027'),'負け年',int((y<0).sum()),'2516計',round(hp.sum()/1e4),'回数',len(t))
    return x,t,hp
O={}
O['個人']=simple('個人',True,True)
O['個人0']=simple('個人',False,False)
O['法人']=simple('法人',False,True)
O['法人0']=simple('法人',False,False)
pickle.dump(O,open('simple_final.pkl','wb'))
