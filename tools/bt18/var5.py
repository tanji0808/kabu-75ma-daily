exec(open('/home/claude/bt18/var4.py').read().split("runc('土台'")[0])
N=pd.read_pickle(D18+'nh_full.pkl')
def nhsrc(use_nb=True,use_spx=True,exitcol='f1_a20_t20'):
    m=(N.sc>=60)&(N.rev!=-1)&(N.rs_pct>=50)&(N.ss<4)&(~N.alert)&N[f'{exitcol}_ret'].notna()
    if use_nb: m&=(N.nb30<=430)
    if use_spx: m&=N.spx_up
    x=N[m]; rr=x[f'{exitcol}_ret']; rr=rr/100 if rr.abs().max()>3 else rr
    return pd.DataFrame(dict(code=x.code,signal=x.signal,entry=x.entry,exit=x[f'{exitcol}_exit'],ret=rr,prio=x.sc,side='新高値',cost=0.002,tv20=x.tv20*1e8))
RBX=lambda k,d:{'capx':np.where((d.mpl<=-10).values,2.0,1.0)} if k=='RB' else {}
keep=A['新高値']
for nb,spx in ((False,True),(True,False),(False,False)):
    A['新高値']=nhsrc(nb,spx).assign(vix=np.nan,t60=np.nan,mpl=np.nan)
    runc(f'新高値 過熱{"あり" if nb else "なし"}・S&P{"あり" if spx else "なし"}',RBX)
A['新高値']=keep
