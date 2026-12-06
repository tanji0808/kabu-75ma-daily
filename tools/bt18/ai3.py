exec(open('/home/claude/bt18/ai2.py').read().split("if __name__")[0])
import sys
DV=DAYS.values; DPOS={d:i for i,d in enumerate(DAYS.strftime('%Y-%m-%d'))}
CL={}; OPN={}
def carr(code):
    if code not in CL:
        df=PX.get(code)
        if df is None: CL[code]=None; OPN[code]=None
        else: CL[code]=df.Close.reindex(DAYS).ffill().values; OPN[code]=df.Open.reindex(DAYS).values
    return CL[code]
def sim4(S,C,use,unit,mx=None,lev=1.0,liq=None,rate=0.028,cap_per=1e12,short=None,side_cap=None,start='2008-05-01',prop=False,ddcut=None,**_):
    mx=dict({'新高値':12,'IPO':10,'IR':20,'RB':10,'KR':1,'GD':10,'TM':1},**(mx or {})); B=C*lev; rows=[]
    for k in use:
        d=S[k]; d=d[d.signal>=start]
        a=np.full(len(d),unit[k]*B); a=np.minimum(a,cap_per if k not in('KR','TM') else 1e13)
        if liq is not None and k not in ('KR','TM') and 'tv20' in d: a=np.minimum(a,d.tv20.fillna(np.inf).values*liq)
        if 'mult' in d.columns: a=np.minimum(a*d['mult'].fillna(1).values,cap_per if k not in('KR','TM') else 1e13)
        d=d.assign(amt=a); rows.append(d[(d.amt>0)])
    x=pd.concat(rows); x['o']=x.side.map({s:i for i,s in enumerate(('GD','KR','TM','RB','IPO','新高値','IR'))}); x=x.sort_values(['entry','o','prio'],ascending=[True,True,False])
    sh=None
    if short is not None:
        sh=short[short.signal>=start].copy(); sh['net']=sh.net*B/1e7; sh['amt']=sh.amt*B/1e7
    op=[]; tk=[]; realcum=0.0; peak=0.0
    shx=sorted(zip(sh.exit,sh.net)) if sh is not None else []; si=0
    TR=('新高値','IPO','IR')
    for ent,grp in x.groupby('entry',sort=True):
        keep=[]
        for q in op:
            if q[1]>ent or q[4]==ent: keep.append(q)
            else: realcum+=q[5]
        op=keep
        while si<len(shx) and str(shx[si][0])<ent: realcum+=shx[si][1]; si+=1
        tm=1.0
        if ddcut:
            ip=DPOS.get(ent,None); u=0.0
            if ip:
                for q in op:
                    c=carr(q[0]); 
                    if c is None: continue
                    o=OPN[q[0]][DPOS[q[4]]] if q[4] in DPOS else np.nan
                    pv=c[ip-1]
                    if o==o and pv==pv and o>0: u+=q[2]*(pv/o-1)
            eqv=realcum+u; peak=max(peak,eqv); r_=(eqv-peak)/B
            for th,mm in ddcut:
                if r_<=-th: tm=min(tm,mm)
        cand=[]; used=sum(q[2] for q in op); cnt={}
        for s_ in op: cnt[s_[3]]=cnt.get(s_[3],0)+1
        codes={q[0] for q in op}
        for r in grp.itertuples():
            amt=r.amt*(tm if r.side in TR else 1.0)
            if amt<=0: continue
            if cnt.get(r.side,0)>=mx[r.side] or r.code in codes: continue
            if side_cap and r.side in side_cap and sum(q[2] for q in op if q[3]==r.side)+sum(c_[1] for c_ in cand if c_[0].side==r.side)+amt>B*side_cap[r.side]*1.0001: continue
            cx=getattr(r,'capx',1.0); cx=1.0 if cx!=cx else cx
            if not prop and used+amt>B*cx*1.0001: continue
            cand.append((r,amt,cx)); cnt[r.side]=cnt.get(r.side,0)+1; codes.add(r.code)
            if not prop: used+=amt
        if prop and cand:
            free=min(B*c_[2] for c_ in cand)-used; tot=sum(c_[1] for c_ in cand)
            sc=max(0.0,min(1.0,free/tot)) if tot>0 else 0
            cand=[(r,a*sc,cx) for r,a,cx in cand if a*sc>=1e5]
        for r,amt,cx in cand:
            net=amt*r.ret-amt*r.cost
            op.append((r.code,r.exit,amt,r.side,r.entry,net))
            tk.append({'code':r.code,'side':r.side,'entry':r.entry,'exit':r.exit,'amt':amt,'net':net,'signal':r.signal,'ret':r.ret})
    t=pd.DataFrame(tk)
    if sh is not None: t=pd.concat([t,sh[['code','side','entry','exit','amt','net','signal','ret']]])
    us=np.zeros(len(DAYS))
    for q in t[t.side!='空売り'].itertuples():
        i=np.searchsorted(DV,np.datetime64(q.entry)); j=np.searchsorted(DV,np.datetime64(q.exit)); us[i:max(j,i+1)]+=q.amt
    it=-np.maximum(us-C,0)*rate/250
    L=pd.concat([t[['exit','net']],pd.DataFrame({'exit':DAYS.strftime('%Y-%m-%d'),'net':it})])
    y=L.groupby(L.exit.str[:4]).net.sum()
    return {},t,y
EXTRA={}
_sim3=sim3
def sim3(*a,**k):
    k.pop('gcap',None); k.pop('cush',None)
    return sim4(*a,**k,**EXTRA)
grp=sys.argv[1]
if grp=='0':
    EXTRA={}; ev('今(sim4で再現)')
if grp=='1':
    EXTRA=dict(prop=True); ev('①当日シグナル比例配分')
if grp=='2':
    for dc,nm in (([(0.05,0.5),(0.10,0.0)],'含み損5%で半分・10%で停止'),([(0.05,0.7),(0.10,0.4)],'5%で0.7・10%で0.4'),([(0.08,0.5)],'8%で半分'),([(0.03,0.7),(0.06,0.4),(0.09,0.0)],'3/6/9%で段階')):
        EXTRA=dict(ddcut=dc); ev('②順張り枠 '+nm)
if grp=='3':
    HB=pd.read_pickle('basket_hb.pkl').reindex(DAYS).fillna(0)
    G=IX['0070'].dropna().pct_change().reindex(DAYS).fillna(0)
    mfirst=pd.Series(DAYS.month,index=DAYS); mfirst=mfirst.ne(mfirst.shift())
    def mkhedge(alt,ratio=0.5,full=False,borrow=0.02,turn=0.004):
        def hedge(us,E,hr_up=0.5,on=None,cash=0.0):
            on=ON0 if on is None else on
            pre=pd.Series(DAYS<'2018-02-02',index=DAYS) if not full else pd.Series(True,index=DAYS)
            pos=-(0.5*us).shift(1).fillna(0); posA=-(ratio*us).shift(1).fillna(0)
            p16=pos.where(~on,min(0.2*E,2e7))*OK*(~pre)
            pA=posA.where(~on,0)*pre
            hp=p16*r16-(-p16.clip(upper=0))*0.0115/250-p16.diff().abs().fillna(0)*0.001
            hp=hp+pA*alt-(-pA)*borrow/250-(-pA)*turn*mfirst-pA.diff().abs().fillna(0)*0.001
            return hp
        return hedge
    for nm,alt,ra,fu in (('③2018年以前は高ベータ弱含み30を売る(50%)',HB,0.5,False),('③同 30%',HB,0.3,False),('③2018年以前はグロース指数を売る(50%)',G,0.5,False),('③全期間 高ベータ弱含み30(50%)',HB,0.5,True)):
        hedge=mkhedge(alt,ra,fu); ev(nm)
if grp=='4':
    pass
