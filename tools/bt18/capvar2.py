exec(open('/home/claude/bt18/rb2516.py').read().split("R={}")[0])
def runP(nm,cap,liq):
    E=1.5e7; carry=0; rows=[]
    for y_ in range(2008,2027):
        kw=dict(lev=1.3,cap_per=(cap(E) if callable(cap) else cap),short=sh,side_cap={'RB':0.30,'GD':0.40})
        if liq: kw['liq']=liq
        _,t,yy=sim2(S,E,useP,unP,**kw)
        ty=t[pd.to_datetime(t.exit).dt.year==y_]; d=mtm(ty,E); us=usof(t)
        pos=-(0.5*us).shift(1).fillna(0); amt=min(0.2*E,2e7); pos=pos.where(~ON,amt)*OK
        hp=pos*r16-(-pos.clip(upper=0))*0.0115/250-pos.diff().abs().fillna(0)*0.001
        x=(d+hp)[DAYS.year==y_]; e=x.cumsum(); dd=(e-e.cummax()).min()
        g=yy.get(str(y_),0)+hp[DAYS.year==y_].sum(); base=g+carry; tx=max(base,0)*0.20315; carry=min(base,0)
        rows.append((y_,E,g,dd,us[DAYS.year==y_].mean()/E)); E+=g-tx
    D=pd.DataFrame(rows,columns=['y','E','g','dd','use'])
    p=D.dd/D.E*100
    print(f'{nm:28s} 最後{E/1e8:5.2f}億 負け年{(D.g<0).sum()} 含み損最悪{p.min():.0f}% 2018以降最悪{p[D.y>=2018].min():.0f}% 2026の使用率{D.use.iloc[-1]*100:.0f}%',flush=True)
runP('上限なし・売買代金の1%まで',1e12,0.01)
runP('上限なし・売買代金の2%まで',1e12,0.02)
runP('上限=資金の3%（最低300万）・代金2%',lambda E:max(3e6,E*0.03),0.02)
