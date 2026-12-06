src=open('/home/claude/bt18/corp_vs.py').read().split("import pickle")[0]
exec(src)
import pickle
C=pickle.load(open('corp_vs_25.pkl','rb'))
kw=dict(lev=1.3,cap_per=1e7,liq=0.02,short=sh,side_cap={'RB':0.30,'GD':0.40})
for y_,E,g,tx,dd in C:
    _,t,yy=sim3(S,E,useP,unP,**kw); us=usof(t)[DAYS.year==y_]
    print(y_, round(E/1e4), '平均使用',round(us.mean()/1e4),'万', f'{us.mean()/E*100:.0f}%','最大',f'{us.max()/E*100:.0f}%','余り平均',round((E-us).clip(lower=0).mean()/1e4),'万',flush=True)
