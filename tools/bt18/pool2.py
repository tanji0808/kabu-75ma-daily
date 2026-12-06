exec(open('/home/claude/bt18/pool.py').read())
def sim2(S,C,use,unit,mx=None,lev=1.0,liq=None,rate=0.028,cap_per=1e12,short=None,day_limit=None,side_cap=None,brake=None,start='2008-05-01'):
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
    closed=[]  # (exit, net) 実現した損益（ブレーキ用）
    if sh is not None: closed=list(zip(sh.exit,sh.net))
    closed.sort(); cdates=[c[0] for c in closed]; ccum=np.cumsum([c[1] for c in closed]) if closed else np.array([])
    op=[]; tk=[]; daycnt={}; peak=0.0; real=[]  # real: 現物の実現損益（exit,net）
    import heapq
    for r in x.itertuples():
        op_new=[]
        for q in op:
            if q[1]>r.entry or q[4]==r.entry: op_new.append(q)
            else: real.append((q[1],q[5]))
        op=op_new
        m=1.0
        if brake:
            pnl=sum(v for e,v in real if e<=r.entry)+ (ccum[np.searchsorted(cdates,r.entry,side='right')-1] if len(cdates) and np.searchsorted(cdates,r.entry,side='right')>0 else 0)
            peak=max(peak,pnl)
            if peak-pnl>=brake[0]: m=brake[1]
        amt=r.amt*m
        cx=getattr(r,'capx',1.0); cx=1.0 if cx!=cx else cx
        if day_limit and r.side in day_limit and daycnt.get((r.side,r.entry),0)>=day_limit[r.side]: continue
        if side_cap and r.side in side_cap and sum(q[2] for q in op if q[3]==r.side)+amt>B*side_cap[r.side]*1.0001: continue
        if sum(1 for q in op if q[3]==r.side)>=mx[r.side] or sum(q[2] for q in op)+amt>B*cx*1.0001 or any(q[0]==r.code for q in op): continue
        net=amt*r.ret-amt*r.cost
        op.append((r.code,r.exit,amt,r.side,r.entry,net)); daycnt[(r.side,r.entry)]=daycnt.get((r.side,r.entry),0)+1
        tk.append({'code':r.code,'side':r.side,'entry':r.entry,'exit':r.exit,'amt':amt,'net':net,'signal':r.signal,'ret':r.ret})
    t=pd.DataFrame(tk)
    if sh is not None: t=pd.concat([t,sh[['code','side','entry','exit','amt','net','signal','ret']]])
    us=np.zeros(len(DAYS)); DV=DAYS.values
    for q in t[t.side!='空売り'].itertuples():
        i=np.searchsorted(DV,np.datetime64(q.entry)); j=np.searchsorted(DV,np.datetime64(q.exit)); us[i:max(j,i+1)]+=q.amt
    it=-np.maximum(us-C,0)*rate/250
    L=pd.concat([t[['exit','net','signal','side']],pd.DataFrame({'exit':DAYS.strftime('%Y-%m-%d'),'net':it,'signal':DAYS.strftime('%Y-%m-%d'),'side':'金利'})])
    eq=L.groupby('exit').net.sum().sort_index().cumsum(); y=L.groupby(L.exit.str[:4]).net.sum()
    P3=lambda a,b:round(L[(L.exit>=a)&(L.exit<b)].net.sum()/1e4)
    r=dict(計=round(L.net.sum()/1e4),落込=round((eq-eq.cummax()).min()/1e4),期1_08_13=P3('2008','2014'),期2_14_19=P3('2014','2020'),期3_20_26=P3('2020','2027'),負け年=int((y<0).sum()),最悪年=round(y.min()/1e4))
    return r,t,y
