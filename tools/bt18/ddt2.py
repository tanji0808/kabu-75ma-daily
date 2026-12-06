exec(open('/home/claude/bt18/ddt.py').read().split("g('新ルール')")[0])
def eps(t,C=1.5e7):
    us=np.zeros(len(DAYS)); DV=DAYS.values
    for q in t[t.side!='空売り'].itertuples():
        i=np.searchsorted(DV,np.datetime64(q.entry)); j=np.searchsorted(DV,np.datetime64(q.exit)); us[i:max(j,i+1)]+=q.amt
    it=pd.Series(-np.maximum(us-C,0)*0.028/250,index=DAYS)
    d=t.groupby('exit').net.sum(); d.index=pd.to_datetime(d.index); d=d.reindex(DAYS,fill_value=0)+it
    eq=d.cumsum(); dd=eq-eq.cummax(); out=[]; tmp=dd.copy()
    for _ in range(3):
        b=tmp.idxmin(); v=tmp.min()
        if v>-150e4: break
        pk=eq[:b].idxmax(); rec=eq[b:][eq[b:]>=eq[pk]]; end=rec.index[0] if len(rec) else DAYS[-1]
        w=t[(pd.to_datetime(t.exit)>pk)&(pd.to_datetime(t.exit)<=b)]
        out.append(f'{pk.date()}→{b.date()} {v/1e4:,.0f}万 '+str((w.groupby('side').net.sum()/1e4).round().astype(int).to_dict())); tmp[pk:end]=0
    return out
def g2(name,S=None,**kw):
    r,t,y=sim2(S or SP,1.5e7,useP,unP,lev=kw.pop('lev',1.3),cap_per=3e6,short=SH0,**kw)
    print(f'{name:40s}',r,flush=True); [print('    ',e) for e in eps(t)]; return r
def RBrule(f):
    S=dict(SP); v=SP['RB']; S['RB']=v.assign(mult=f(v)); return S
S1=RBrule(lambda v:np.where((v.n200<0)&(v.t20x>-0.03),0.0,v.mult))
#
for k in ('GD','RB'):
    v=SP[k].copy(); v['P']=pd.cut(v.signal.str[:4].astype(int),[2007,2013,2019,2026],labels=['08-13','14-19','20-26'])
    v['b']=pd.cut(v.n200,[-1,-0.3,-0.2,-0.1,0,1])
    print(k); print(v.pivot_table(index='b',columns='P',values='ret',aggfunc=['mean','size'],observed=False).round(3).to_string())
def combo(gd_th=None,rb_cap=None,gd_cap=None,rbr=True,lev=1.3,name=''):
    S=dict(SP)
    if rbr: S['RB']=SP['RB'].assign(mult=np.where((SP['RB'].n200<0)&(SP['RB'].t20x>-0.03),0.0,SP['RB'].mult))
    if gd_th is not None: S['GD']=SP['GD'].assign(mult=np.where(SP['GD'].n200<=gd_th,0.0,SP['GD'].mult))
    sc_={}
    if rb_cap: sc_['RB']=rb_cap
    if gd_cap: sc_['GD']=gd_cap
    return g2(name,S,side_cap=sc_ or None,lev=lev)
print('=====')
for gth in (-0.15,-0.20,-0.25):
    combo(gd_th=gth,name=f'RB規則＋GD 日経200日線{gth:.0%}以下見送り')
combo(gd_th=-0.20,rb_cap=0.30,name='＋RB合計30%まで')
combo(gd_th=-0.20,rb_cap=0.30,gd_cap=0.30,name='＋RB・GD合計30%まで')
combo(gd_th=-0.20,rb_cap=0.30,gd_cap=0.30,lev=1.15,name='＋信用1.15倍')
print('=====2')
def combo2(rbc,gdc,lev=1.3):
    S=dict(SP)
    S['RB']=SP['RB'].assign(mult=np.where((SP['RB'].n200<0)&(SP['RB'].t20x>-0.03),0.0,SP['RB'].mult))
    S['GD']=SP['GD'].assign(mult=np.where(SP['GD'].n200<=-0.20,0.0,SP['GD'].mult))
    r,t,y=sim2(S,1.5e7,useP,unP,lev=lev,cap_per=3e6,short=SH0,side_cap={'RB':rbc,'GD':gdc})
    neg={k:int(round(v/1e4)) for k,v in y.items() if v<0}
    print(f'RB{rbc:.0%} GD{gdc:.0%} 信用{lev}',r,'負けた年',neg,flush=True); return r,t,y
for rbc,gdc in ((0.25,0.25),(0.3,0.3),(0.35,0.35),(0.4,0.3),(0.3,0.4),(0.4,0.4),(0.5,0.3)):
    combo2(rbc,gdc)
