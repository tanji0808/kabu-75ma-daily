exec(open('/home/claude/bt18/screen.py').read().split("S=load_src()")[0])
S0=load_src(); SH=pd.read_pickle(D18+'short.pkl')
A={k:addm(v,strict=(k=='GD')) for k,v in S0.items()}
def run(name,rule,short=True):
    S={k:v.assign(**rule(k,v)) if rule(k,v) else v for k,v in A.items()}
    r,t,y=sim(S,1.5e7,PUSE,UN,lev=1.3,cap_per=3e6,short=SH if short else None)
    print(f'{name:40s}',{a:r[a] for a in ('計','落込','期1_08_13','期2_14_19','期3_20_26','負け年','最悪年','RB','GD','IR','新高値')},flush=True); return r
one=lambda k,d:{}
run('今のルール（増額なし）',one)
run('RB VIX20以上×2',lambda k,d:{'mult':np.where(d.vix>=20,2.0,1.0)} if k=='RB' else {})
for th in (-0.03,-0.05,-0.08):
    run(f'RB TOPIX20日{th:+.0%}以下×2',lambda k,d,th=th:{'mult':np.where(d.t20<=th,2.0,1.0)} if k=='RB' else {})
for th in (0.0,0.02,-0.02):
    run(f'RB TOPIX20日{th:+.0%}より上は見送り',lambda k,d,th=th:{'mult':np.where(d.t20>th,0.0,1.0)} if k=='RB' else {})
run('RB t20>0見送り＋t20≤-5%×2',lambda k,d:{'mult':np.where(d.t20>0,0.0,np.where(d.t20<=-0.05,2.0,1.0))} if k=='RB' else {})
for th in (0.08,0.10,0.15):
    run(f'IR TOPIX60日+{th:.0%}以上は見送り',lambda k,d,th=th:{'mult':np.where(d.t60>=th,0.0,1.0)} if k=='IR' else {})
for th in (-0.20,-0.25,-0.30):
    run(f'GD TOPIX60日{th:+.0%}以下は見送り',lambda k,d,th=th:{'mult':np.where(d.t60<=th,0.0,1.0)} if k=='GD' else {})
for th in (0.0,0.02):
    run(f'新高値 TOPIX20日{th:+.0%}未満は見送り',lambda k,d,th=th:{'mult':np.where(d.t20<th,0.0,1.0)} if k=='新高値' else {})
