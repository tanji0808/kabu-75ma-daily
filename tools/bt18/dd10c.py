exec(open('/home/claude/bt18/dd10.py').read())
S,sh=CF['休む']
for lv in (0.8,0.65,0.5,1.3):
    E=1.5e7; carry=0; ws=[]; ps=[]
    for y_ in range(2008,2027):
        _,t,yy=sim2(S,E,useP,unP,lev=lv,cap_per=3e6,short=sh,side_cap={'RB':0.30,'GD':0.40})
        t=t[pd.to_datetime(t.exit).dt.year==y_]; d=mtm(t,E); d=d[d.index.year==y_]; e=d.cumsum(); ws.append((e-e.cummax()).min()/E*100)
        g=yy.get(str(y_),0); ps.append(g/E*100); base=g+carry; tx=max(base,0)*0.20315; carry=min(base,0); E+=g-tx
    ws=np.array(ws); print(f'信用{lv}倍 複利の最後 {E/1e4:,.0f}万 年内含み損 最悪{ws.min():.1f}% 15%超え{(ws<-15).sum()}年 10%超え{(ws<-10).sum()}年 負け年{(np.array(ps)<0).sum()} 利益%平均{np.mean(ps):.0f}', [round(x) for x in ws],flush=True)
