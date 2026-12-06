exec(open('/home/claude/bt18/rb2516.py').read().split("R={}")[0])
C0=1e7; CAP=1e7
r,t,yy=sim2(S,C0,useP,unP,lev=1.3,cap_per=CAP,liq=0.02,short=sh,side_cap={'RB':0.30,'GD':0.40})
us=usof(t); pos=-(0.5*us).shift(1).fillna(0); pos=pos.where(~ON,min(0.2*C0,2e7))*OK
hp=pos*r16-(-pos.clip(upper=0))*0.0115/250-pos.diff().abs().fillna(0)*0.001
t2=t.copy(); t2['exit']=pd.to_datetime(t2.exit); d=t2.groupby('exit').net.sum().reindex(DAYS,fill_value=0)
it=-np.maximum(us-C0,0)*0.028/250
x=d+hp+it; eq=x.cumsum(); y=x.groupby(x.index.year).sum()
m=mtm(t,C0)+hp; e2=m.cumsum()
print('単利 計',round(x.sum()/1e4),'年平均',round(x.sum()/1e4/18.55),'落込',round((eq-eq.cummax()).min()/1e4),'含み',round((e2-e2.cummax()).min()/1e4),'負け年',int((y<0).sum()),'2516',round(hp.sum()/1e4))
pickle.dump({'個人':(x,t,hp)},open('simple_p1000.pkl','wb'))
E=C0; carry=0; rows=[]
for y_ in range(2008,2027):
    _,tt,yy2=sim2(S,E,useP,unP,lev=1.3,cap_per=CAP,liq=0.02,short=sh,side_cap={'RB':0.30,'GD':0.40})
    ty=tt[pd.to_datetime(tt.exit).dt.year==y_]; dd_=mtm(ty,E); us=usof(tt)
    pos=-(0.5*us).shift(1).fillna(0); pos=pos.where(~ON,min(0.2*E,2e7))*OK
    hp2=pos*r16-(-pos.clip(upper=0))*0.0115/250-pos.diff().abs().fillna(0)*0.001
    xx=(dd_+hp2)[DAYS.year==y_]; ee=xx.cumsum(); ddv=(ee-ee.cummax()).min()
    g=yy2.get(str(y_),0)+hp2[DAYS.year==y_].sum(); base=g+carry; tx=max(base,0)*0.20315; carry=min(base,0)
    rows.append((y_,E,g,tx,ddv)); E+=g-tx
D=pd.DataFrame(rows,columns=['y','E','g','tx','dd']); D.to_pickle('comp_p1000.pkl'); p=D.dd/D.E*100
print('複利 最後',round(E/1e8,2),'億 負け年',(D.g<0).sum(),'最悪含み',round(p.min()),'2018以降',round(p[D.y>=2018].min()))
