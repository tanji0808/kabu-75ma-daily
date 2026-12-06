exec(open('/home/claude/bt18/robust2.py').read().split("print('個人 数字をずらす')")[0])
import itertools
def P2(rb_n=0.0,rb_t=-0.02,gd_n=-0.15,caps=None,lev=1.3):
    S=dict(SP)
    S['RB']=SP['RB'].assign(mult=np.where((SP['RB'].n200<rb_n)&(SP['RB'].t20x>rb_t),0.0,SP['RB'].mult))
    S['GD']=SP['GD'].assign(mult=np.where(SP['GD'].n200<=gd_n,0.0,SP['GD'].mult))
    r,t,y=sim2(S,1.5e7,useP,unP,lev=lev,cap_per=3e6,short=SH0,side_cap=caps)
    return r,t
res=[]
for rbc,gdc,nhc,irc,lev in itertools.product((0.15,0.20,0.25),(0.20,0.30,0.40),(None,0.30),(None,0.40),(1.3,1.15)):
    caps={'RB':rbc,'GD':gdc}
    if nhc: caps['新高値']=nhc
    if irc: caps['IR']=irc
    r,t=P2(caps=caps,lev=lev); res.append(dict(RB=rbc,GD=gdc,NH=nhc,IR=irc,lev=lev,**{a:r[a] for a in ('計','落込','期1_08_13','期2_14_19','期3_20_26','負け年','最悪年')}))
R=pd.DataFrame(res); pd.set_option('display.width',250)
print(R.sort_values('計',ascending=False).to_string(index=False))
R.to_pickle(D18+'dd2_personal.pkl')
