exec(open('/home/claude/bt18/ai2.py').read().split("if __name__")[0])
def ctax(g): return 0 if g<=0 else min(g,8e6)*0.25+max(g-8e6,0)*0.34
Y0=2017
def corp(E):
    rows=[]; carry=0
    for y_ in range(Y0,2027):
        _,t,yy=sim2(SCx,E,useC,unC,lev=1.0,liq=0.05,side_cap={'RB':0.40})
        us=usof(t); amt=np.minimum(min(0.2*E,2e7),np.maximum(E-us,0)).shift(1).fillna(0)
        pos=pd.Series(0.0,index=DAYS).where(~ON,amt)*OK; hp=pos*r16-pos.diff().abs().fillna(0)*0.001
        ty=t[pd.to_datetime(t.exit).dt.year==y_]; xx=(mtm(ty,E)+hp)[DAYS.year==y_]; ee=xx.cumsum(); dd=(ee-ee.cummax()).min()
        g=yy.get(str(y_),0)+hp[DAYS.year==y_].sum(); base=g+carry; tx=ctax(base); carry=min(base,0)
        rows.append((y_,E,g,tx,dd)); E+=g-tx
    return rows,E
def pers(E):
    rows=[]; carry=0
    kw=dict(lev=1.3,cap_per=1e7,liq=0.02,short=sh,side_cap={'RB':0.30,'GD':0.40})
    for y_ in range(Y0,2027):
        _,t,yy=sim3(S,E,useP,unP,**kw)
        ty=t[pd.to_datetime(t.exit).dt.year==y_]; us=usof(t); hp=hedge(us,E)
        xx=(mtm(ty,E)+hp)[DAYS.year==y_]; ee=xx.cumsum(); dd=(ee-ee.cummax()).min()
        g=yy.get(str(y_),0)+hp[DAYS.year==y_].sum(); base=g+carry; tx=ctax(base); carry=min(base,0)
        rows.append((y_,E,g,tx,dd)); E+=g-tx
    return rows,E
import pickle
A=corp(5e7); print('法人 done',flush=True)
B=pers(2e7); print('個人 done',flush=True)
pickle.dump((A,B),open('corp_vs.pkl','wb'))
for (ra,ea),nm in ((A,'法人ルール5,000万'),(B,'個人のやり方2,000万')):
    print(nm)
    for y_,E,g,tx,dd in ra[0] if False else ra:
        print(f'  {y_} 期首{E/1e4:8.0f} 利益{g/1e4:+7.0f} 税{tx/1e4:6.0f} 期末{(E+g-tx)/1e4:8.0f} 年内最大落込{dd/1e4:6.0f}({dd/E*100:5.1f}%)')
    print('  最終',round(ea/1e4),'万')
