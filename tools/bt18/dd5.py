exec(open('/home/claude/bt18/dd4.py').read().split("rows=[]")[0])
base_mult=SP['RB']['mult'].copy()
rows=[]
for vm in (2.0,1.5,1.0):
    SP['RB']=SP['RB'].assign(mult=np.where(SP['RB'].vix>=20,vm,1.0))
    for rbc in (0.20,0.25,0.30):
        for shk in (1.0,0.7):
            r,t=P3({'RB':rbc,'GD':0.4},shk); rows.append(dict(VIX増額=vm,RB=rbc,空売り倍率=shk,**{a:r[a] for a in ('計','落込','期1_08_13','期2_14_19','期3_20_26','負け年','最悪年')}))
R=pd.DataFrame(rows); print(R.sort_values('計',ascending=False).to_string(index=False))
