exec(open('/home/claude/bt18/final3.py').read().split("r,t,y=sim2(SPx")[0])
def P_(rb_n=0.0,rb_t=-0.03,gd_n=-0.20,rbc=0.30,gdc=0.40):
    S=dict(SP)
    S['RB']=SP['RB'].assign(mult=np.where((SP['RB'].n200<rb_n)&(SP['RB'].t20x>rb_t),0.0,SP['RB'].mult))
    S['GD']=SP['GD'].assign(mult=np.where(SP['GD'].n200<=gd_n,0.0,SP['GD'].mult))
    r,t,y=sim2(S,1.5e7,useP,unP,lev=1.3,cap_per=3e6,short=SH0,side_cap={'RB':rbc,'GD':gdc})
    return r
print('個人 数字をずらす')
for kw in ():#:-0.15},{'gd_n':-0.25},{'rbc':0.25},{'rbc':0.35},{'gdc':0.30},{'gdc':0.50}):
    r=P_(**kw); print(kw or '今の設定',{a:r[a] for a in ('計','落込','期1_08_13','期2_14_19','期3_20_26','負け年','最悪年')},flush=True)
def C_(rb_n=0.0,rb_t=-0.03,rbc=0.40):
    S=dict(SC); S['RB']=SC['RB'].assign(mult=np.where((SC['RB'].n200<rb_n)&(SC['RB'].t20x>rb_t),0.0,1.0))
    r,t,y=sim2(S,5e7,useC,unC,liq=0.05,side_cap={'RB':rbc}); return r
print('法人 数字をずらす')
for kw in ():#,{'rbc':0.45}):
    r=C_(**kw); print(kw or '今の設定',{a:r[a] for a in ('計','落込','期1_08_13','期2_14_19','期3_20_26','負け年','最悪年')},flush=True)
print('安全寄り')
for kw in ({'rbc':0.25,'gd_n':-0.15},{'rbc':0.25,'gd_n':-0.15,'rb_t':-0.02}):
    r=P_(**kw); print(kw,{a:r[a] for a in ('計','落込','期1_08_13','期2_14_19','期3_20_26','負け年','最悪年')},flush=True)
