exec(open('/home/claude/bt18/final2.py').read().split("r,t,y=sim(SP,1.5e7")[0])
exec(open('/home/claude/bt18/pool2.py').read())
n=MAC.n225.dropna(); n200=n/n.rolling(200).mean()-1
for k in SP: SP[k]['n200']=prior(n200,SP[k].signal,1); SP[k]['t20x']=prior(TPX/TPX.shift(20)-1,SP[k].signal,0)
def g(name,S=None,**kw):
    r,t,y=sim2(S or SP,1.5e7,useP,unP,lev=kw.pop('lev',1.3),cap_per=3e6,short=SH0,**kw)
    print(f'{name:40s}',r,flush=True); return r
g('新ルール')
g('RB 1日2件まで',day_limit={'RB':2}); g('RB 1日3件まで',day_limit={'RB':3})
g('RB 合計で資金の20%まで',side_cap={'RB':0.20}); g('RB 合計で資金の30%まで',side_cap={'RB':0.30})
g('GD 合計で資金の20%まで',side_cap={'GD':0.20}); g('GD 1日3件まで',day_limit={'GD':3})
def RBrule(f):
    S=dict(SP); v=SP['RB']; S['RB']=v.assign(mult=f(v)); return S
g('RB 日経200日線の下で市場の下げ小さい時は見送り',RBrule(lambda v:np.where((v.n200<0)&(v.t20x>-0.03),0.0,v.mult)))
g('RB VIX増額はTOPIX20日−3%以下の時だけ',RBrule(lambda v:np.where((v.vix>=20)&(v.t20x>-0.03),1.0,v.mult)))
for th,mu in ((300e4,0.5),(500e4,0.5),(300e4,0.0)):
    g(f'ブレーキ：{th/1e4:.0f}万減ったら{mu}倍',brake=(th,mu))
g('信用なし（1.0倍）',lev=1.0)
