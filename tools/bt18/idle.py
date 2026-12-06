exec(open('/home/claude/bt18/rb2516.py').read().split("R={}")[0])
for E in (1.5e7,5e7,1e8,2e8,4e8):
    _,t,yy=sim2(S,E,useP,unP,lev=1.3,cap_per=3e6,short=sh,side_cap={'RB':0.30,'GD':0.40})
    us=usof(t)[DAYS>='2016-01-01']
    print(f'個人 資金{E/1e4:,.0f}万: 買いに使う平均{us.mean()/E*100:.0f}% 多い時(95%){us.quantile(0.95)/E*100:.0f}% 最大{us.max()/E*100:.0f}% → 使わないお金の平均{(E-us.mean())/1e4:,.0f}万',flush=True)
for E in (5e7,1e8,3e8):
    _,t,yy=sim2(SCx,E,useC,unC,lev=1.0,liq=0.05,side_cap={'RB':0.40})
    us=usof(t)[DAYS>='2016-01-01']
    print(f'法人 資金{E/1e4:,.0f}万: 平均{us.mean()/E*100:.0f}% 95%{us.quantile(0.95)/E*100:.0f}% 最大{us.max()/E*100:.0f}%',flush=True)
