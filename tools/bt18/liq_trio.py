exec(open('/home/claude/bt18/rb2516.py').read().split("R={}")[0])
def runP(nm,short,buy,cap=3e6):
    E=1.5e7; carry=0; rows=[]
    for y_ in range(2008,2027):
        _,t,yy=sim2(S,E,useP,unP,lev=1.3,cap_per=cap,liq=0.02,short=sh,side_cap={'RB':0.30,'GD':0.40})
        ty=t[pd.to_datetime(t.exit).dt.year==y_]; d=mtm(ty,E); us=usof(t)
        pos=pd.Series(0.0,index=DAYS)
        if short: pos=-(0.5*us).shift(1).fillna(0)
        if buy: pos=pos.where(~ON,min(0.2*E,2e7))
        pos=pos*OK
        hp=pos*r16-(-pos.clip(upper=0))*0.0115/250-pos.diff().abs().fillna(0)*0.001
        x=(d+hp)[DAYS.year==y_]; e=x.cumsum(); dd=(e-e.cummax()).min()
        g=yy.get(str(y_),0)+hp[DAYS.year==y_].sum(); base=g+carry; tx=max(base,0)*0.20315; carry=min(base,0)
        rows.append((y_,E,g,tx,dd)); E+=g-tx
    D=pd.DataFrame(rows,columns=['y','E','g','tx','dd']); D.to_pickle(f'liq_{nm}.pkl'); p=D.dd/D.E*100
    print(f'{nm} 最後{E/1e8:.2f}億 負け年{(D.g<0).sum()} 2018以降最悪{p[D.y>=2018].min():.0f}%',flush=True)
runP('なし',False,False); runP('保険',True,False); runP('保険と買い',True,True); runP('保険と買い_1000万',True,True,1e7)
