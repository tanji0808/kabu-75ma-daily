exec(open('/home/claude/bt18/nh_ir.py').read())
per=lambda d:d.groupby(pd.cut(d.signal.str[:4].astype(int),[2007,2013,2019,2026],labels=['08-13','14-19','20-26']),observed=False).ret.agg(['size','mean',lambda s:(s>0).mean()]).round(3)
h=pd.read_csv('data/jq/master_history.csv.gz',dtype=str,usecols=['Date','Code','MrgnNm']); h['c4']=h.Code.str[:4]
KIND={c:(g.Date.tolist(),g.MrgnNm.tolist()) for c,g in h.sort_values('Date').groupby('c4')}
def taishaku(code,d):
    kd=KIND.get(code)
    if not kd: return False
    j=bisect.bisect_right(kd[0],d)-1; return j>=0 and kd[1][j]=='貸借'
def short_exit(a,e,stop=0.10,tp=None,hold=40,trail=None):
    """空売り：e日の寄りで売り。損切り＝買値の+stop（日中の高値）、利確＝−tp（日中の安値）。hold日目の引けで買い戻し。戻り値＝利益率（売り値基準）"""
    o,h,l,c=a['o'],a['h'],a['l'],a['c']; n=len(c); ent=o[e]; lowc=ent
    for k in range(hold):
        i=e+k
        if i>=n: return 1-c[n-1]/ent, n-1
        sl=ent*(1+stop)
        if trail is not None: sl=min(sl,lowc*(1+trail))
        if k>0 and o[i]>=sl: return 1-o[i]/ent,i
        if h[i]>=sl: return 1-sl/ent,i
        if tp and l[i]<=ent*(1-tp): return tp,i
        lowc=min(lowc,c[i])
    i=min(e+hold-1,n-1); return 1-c[i]/ent,i
# A) 悪い決算の空売り
E=pd.read_csv('backtest/ir_events.csv.gz',dtype={'code':str})
bad=lambda ev:(ev.get('kind')=='業績修正' and (ev.get('rev') if ev.get('rev')==ev.get('rev') else 9)<=-0.15) or (str(ev.get('kind','')).startswith('決算') and (ev.get('fchg') if ev.get('fchg')==ev.get('fchg') else 9)<=-0.05) or (ev.get('kind')=='決算FY' and (ev.get('guide') if ev.get('guide')==ev.get('guide') else 9)<=-0.20)
rowsA={}
for ev in E.to_dict('records'):
    if not bad(ev): continue
    if not (ev['day']<=-0.05 and ev['clv']==ev['clv'] and ev['clv']<=0.3 and ev['tv20']>=1e8): continue
    code=ev['code']; rd=ev['rdate']
    if code not in P or not taishaku(code,rd): continue
    a=arr(code); i=a['i'].get(rd)
    if i is None or i+1>=len(a['c']): continue
    for prm in ((0.10,None,20,None),(0.10,None,40,None),(0.10,None,60,None),(0.08,None,40,0.10),(0.10,0.20,40,None)):
        r,ix=short_exit(a,i+1,*prm)
        days=ix-(i+1)+1; r=r-0.002-0.011*days/250
        rowsA.setdefault(prm,[]).append(dict(code=code,signal=rd,entry=a['d'][i+1],exit=a['d'][ix],ret=r,prio=-ev['day'],side='SB',cost=0.0,tv20=ev['tv20']))
for prm,v in rowsA.items():
    d=pd.DataFrame(v).drop_duplicates(['code','signal']); print('悪い決算の空売り',prm,len(d)); print(per(d).to_string())
pickle.dump({k:pd.DataFrame(v).drop_duplicates(['code','signal']) for k,v in rowsA.items()},open('/home/claude/bt18/sb.pkl','wb'))
# B) 新安値の空売り
rowsB={}
t200=TPX/TPX.rolling(200).mean()-1
for code in U:
    if code not in P: continue
    a=arr(code); c,l,v=a['c'],a['l'],a['v']; n=len(c)
    if n<300: continue
    lo=pd.Series(l).rolling(250).min().shift(1).to_numpy(); tv=pd.Series(c*v).rolling(20).mean().to_numpy()
    for t in range(260,n-1):
        if not (c[t]<lo[t] and c[t-1]>=lo[t-1] and tv[t]>=1e8): continue
        win=l[t-250:t]; pi=t-250+int(np.argmin(win))
        if t-pi<5: continue
        d=a['d'][t]
        if not taishaku(code,d): continue
        tt=t200.asof(pd.Timestamp(d))
        for prm in ((0.08,None,40,None),(0.08,None,60,0.15),(0.10,0.20,60,None)):
            r,ix=short_exit(a,t+1,*prm); days=ix-t; r=r-0.002-0.011*days/250
            rowsB.setdefault(prm,[]).append(dict(code=code,signal=d,entry=a['d'][t+1],exit=a['d'][ix],ret=r,prio=0,side='SL',cost=0.0,tv20=tv[t],t200=tt))
for prm,v in rowsB.items():
    d=pd.DataFrame(v); print('新安値の空売り',prm,len(d)); print(per(d).to_string())
    print('  TOPIXが200日線の下の時だけ'); print(per(d[d.t200<0]).to_string())
pickle.dump({k:pd.DataFrame(v) for k,v in rowsB.items()},open('/home/claude/bt18/sl.pkl','wb'))
