exec(open('/home/claude/bt18/ddc2.py').read().split("rows=[]")[0])
def C3(caps,lev,rb_t=-0.02):
    S=dict(SC); S['RB']=SC['RB'].assign(mult=np.where((SC['RB'].n200<0)&(SC['RB'].t20x>rb_t),0.0,1.0))
    r,t,y=sim2(S,5e7,useC,unC,lev=lev,liq=0.05,side_cap=caps); return r,t
rows=[]
for lev in (0.6,0.7,0.8):
    for caps in ({'RB':0.4},{'RB':0.4,'新高値':0.3},{'RB':0.3,'新高値':0.3,'IR':0.3}):
        r,t=C3(caps,lev); rows.append(dict(使う割合=lev,caps=str(caps),**{a:r[a] for a in ('計','落込','期1_08_13','期2_14_19','期3_20_26','負け年','最悪年')}))
R=pd.DataFrame(rows); pd.set_option('display.width',250); print(R.sort_values('計',ascending=False).to_string(index=False))
r,t=C3({'RB':0.4,'新高値':0.3},0.7); eps(t,5e7)
