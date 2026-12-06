exec(open('/home/claude/bt18/dd3.py').read().split("for caps in (")[0])
import itertools
def C2(caps,rb_t=-0.02,rb_n=0.0,nh_n=None):
    S=dict(SC); S['RB']=SC['RB'].assign(mult=np.where((SC['RB'].n200<rb_n)&(SC['RB'].t20x>rb_t),0.0,1.0))
    if nh_n is not None:
        v=SC['新高値']; nn=prior(n200,v.signal,1); S['新高値']=v.assign(mult=np.where(nn<nh_n,0.0,1.0))
    r,t,y=sim2(S,5e7,useC,unC,liq=0.05,side_cap=caps); return r,t
rows=[]
for rbc,nhc,irc,ipc in itertools.product((0.2,0.3,0.4),(None,0.3,0.2),(None,0.3),(None,0.3)):
    caps={'RB':rbc}
    if nhc: caps['新高値']=nhc
    if irc: caps['IR']=irc
    if ipc: caps['IPO']=ipc
    r,t=C2(caps); rows.append(dict(RB=rbc,NH=nhc,IR=irc,IPO=ipc,**{a:r[a] for a in ('計','落込','期1_08_13','期2_14_19','期3_20_26','負け年','最悪年')}))
R=pd.DataFrame(rows); print(R.sort_values('計',ascending=False).head(30).to_string(index=False)); print(R[R.落込>=-520].sort_values('計',ascending=False).head(10).to_string(index=False))
R.to_pickle(D18+'ddc2.pkl')
