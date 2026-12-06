exec(open('/home/claude/bt18/var1.py').read().split("one=lambda")[0])
def R(rb=True,gd=-0.25):
    def f(k,d):
        if k=='RB' and rb: return {'mult':np.where(d.vix>=20,2.0,1.0)}
        if k=='GD' and gd is not None: return {'mult':np.where(d.t60<=gd,0.0,1.0)}
        return {}
    return f
for gd in (-0.20,-0.22,-0.25,-0.28):
    run(f'RB VIX×2 + GD t60≤{gd:.0%}見送り',R(True,gd))
S={k:v.assign(**R(True,-0.25)(k,v)) if R(True,-0.25)(k,v) else v for k,v in A.items()}
r,t,y=sim(S,1.5e7,PUSE,UN,lev=1.3,cap_per=3e6,short=SH)
print((t.assign(y=t.exit.str[:4]).pivot_table(index='side',columns='y',values='net',aggfunc='sum')/1e4).round().fillna(0).astype(int).to_string())
pickle.dump((r,t,y),open(D18+'v2_personal.pkl','wb'))
