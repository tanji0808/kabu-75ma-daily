exec(open('/home/claude/bt18/dd3.py').read().split("for caps in (")[0])
def P3(caps,shk=1.0,lev=1.3,rb_t=-0.02,gd_n=-0.15):
    global SH0
    keep=SH0; SH0=keep.assign(net=keep.net*shk,amt=keep.amt*shk)
    try:
        r,t=P2(caps=caps,lev=lev,rb_t=rb_t,gd_n=gd_n)
    finally: SH0=keep
    return r,t
rows=[]
for rbc in (0.20,0.25):
    for nhc in (None,0.30,0.25):
        for shk in (1.0,0.7,0.5):
            caps={'RB':rbc,'GD':0.4}
            if nhc: caps['新高値']=nhc
            r,t=P3(caps,shk); rows.append(dict(RB=rbc,NH=nhc,空売り倍率=shk,**{a:r[a] for a in ('計','落込','期1_08_13','期2_14_19','期3_20_26','負け年','最悪年')}))
R=pd.DataFrame(rows); print(R.sort_values('計',ascending=False).to_string(index=False))
