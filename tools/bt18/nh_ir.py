exec(open('/home/claude/bt18/methods.py').read())
import ir_rules, kabu_75ma_search as k
# ---------- 1株あたりの数字の推移（決算の時点ごと）
def fund_series():
    F=fins(); S={}
    for code,recs in F.items():
        ds=[];vals=[]
        for n in range(1,len(recs)+1):
            if n<len(recs) and recs[n]['DiscDate']==recs[n-1]['DiscDate']: continue
            f=sp.pit_fund(recs[:n]); sh=None
            for r in reversed(recs[:n]):
                if r['ShOutFY']==r['ShOutFY'] and r['ShOutFY']: sh=r['ShOutFY']-(r['TrShFY'] if r['TrShFY']==r['TrShFY'] else 0); break
            div=f.get('div') if f.get('div') is not None else f.get('tdiv')
            ds.append(recs[n-1]['DiscDate']); vals.append((f.get('eps'),f.get('bps'),div,f.get('om'),sh))
        S[code]=(ds,vals)
    return S
def fval(S,code,d):
    x=S.get(code)
    if not x: return None
    i=bisect.bisect_right(x[0],d)-1
    return x[1][i] if i>=0 else None
def close_on(code,d):
    if code not in P: return None
    a=arr(code); i=bisect.bisect_right(a['d'],d)-1
    return a['c'][i] if i>=0 and (pd.Timestamp(d)-pd.Timestamp(a['d'][i])).days<=7 else None
SEC=None
def sectors():
    global SEC
    if SEC is None:
        h=pd.read_csv('data/jq/master_history.csv.gz',dtype=str).sort_values('Date').drop_duplicates('Code',keep='last')
        SEC={c[:4]:(s,int(n) if str(n).isdigit() else None) for c,s,n in zip(h.Code,h.S33Nm,h.S33)}
    return SEC
def nh(exitcol='f1_a20_t20'):
    N=pd.read_csv('backtest/newhigh_candidates_11y.csv.gz',dtype={'code':str})
    T=pd.read_csv('backtest/nh_trail_freq.csv.gz',dtype={'code':str})
    N=N.merge(T[['code','signal',f'{exitcol}_ret',f'{exitcol}_exit']],on=['code','signal'],how='left')
    S=fund_series(); SC=sectors(); MA=load_alert()
    # 業種のPER中央値（合図の日ごと）
    univ=[c for c in U if c in P]
    med={}
    for d in sorted(N.signal.unique()):
        per={}
        for c in univ:
            v=fval(S,c,d); px=close_on(c,d) if v else None
            if v and px and v[0] and v[0]>0:
                p_=px/v[0]
                if 0<p_<200: per.setdefault(SC.get(c,(None,None))[0],[]).append(p_)
        med[d]={s:float(np.median(v)) for s,v in per.items() if v}
    # 業種の空売り比率（直近5日平均）
    s=pd.read_csv('data/jq/short_ratio.csv.gz')
    for c_ in ('SellExShortVa','ShrtWithResVa','ShrtNoResVa'): s[c_]=pd.to_numeric(s[c_],errors='coerce')
    s['ratio']=(s.ShrtWithResVa+s.ShrtNoResVa)/(s.SellExShortVa+s.ShrtWithResVa+s.ShrtNoResVa)*100
    pv=s.pivot_table(index='Date',columns='S33',values='ratio').sort_index().rolling(5,min_periods=1).mean()
    # 空売り残高報告
    r=pd.read_csv('data/jq/short_sale_report.csv.gz',dtype={'Code':str},usecols=['DiscDate','Code','SSName','FundName','ShrtPosToSO'])
    r['ShrtPosToSO']=pd.to_numeric(r.ShrtPosToSO,errors='coerce'); r['c4']=r.Code.str[:4]; r['h']=r.SSName.astype(str)+'|'+r.FundName.astype(str)
    RG={c:g.sort_values('DiscDate') for c,g in r.groupby('c4')}
    def ssum(c,d):
        g=RG.get(c)
        if g is None: return 0.0
        lo=(pd.Timestamp(d)-pd.Timedelta(days=365)).strftime('%Y-%m-%d'); x=g[(g.DiscDate>=lo)&(g.DiscDate<=d)].drop_duplicates('h',keep='last')
        return float(x[x.ShrtPosToSO>=0.005].ShrtPosToSO.sum()*100)
    rows=[]
    for x in N.itertuples():
        d=x.signal; v=fval(S,x.code,d); px=x.close
        eps,bps,div=(v[0],v[1],v[2]) if v else (None,None,None)
        pbr=px/bps if bps and bps>0 else None; dy=div/px*100 if div is not None else None
        per=px/eps if eps and eps>0 else None; sname,scode=SC.get(x.code,(None,None)); mp=med.get(d,{}).get(sname)
        per_rel=per/mp if per and mp else None
        srv=None
        if scode is not None and scode in pv.columns:
            q=pv[scode][pv.index<=d]
            if len(q) and (pd.Timestamp(d)-pd.Timestamp(q.index[-1])).days<=10: srv=q.iloc[-1]
        ok=[pbr is not None and pbr<1.07, x.rank==x.rank and x.rank>=6, bool(x.tpx_new), dy is not None and dy>=2.31, per_rel is not None and per_rel<0.95,
            srv is not None and srv<40.61, x.dsince==x.dsince and x.dsince<=9, x.lsh==x.lsh and x.lsh>=0.36, x.above_low>=60.19]
        w=[20,20,15,10,10,10,5,5,5]; sc_=sum(a_ for a_,o_ in zip(w,ok) if o_)
        rows.append(dict(sc=sc_,pbr=pbr,dy=dy,per_rel=per_rel,srv=srv,ss=ssum(x.code,d),alert=alerted(MA,x.code,d)))
    F_=pd.DataFrame(rows); N=pd.concat([N.reset_index(drop=True),F_],axis=1)
    # 市場の過熱：買った日が30〜6日前の新高値ブレイクの件数
    ent=pd.to_datetime(N.entry); cnt=ent.value_counts().sort_index()
    def nb30(d):
        t=pd.Timestamp(d); return int(cnt[(cnt.index>=t-pd.Timedelta(days=30))&(cnt.index<=t-pd.Timedelta(days=6))].sum())
    N['nb30']=[nb30(d) for d in N.signal]
    spx=MAC.spx.dropna(); ma=spx.rolling(200).mean()
    def spx_up(d):
        s_=spx[spx.index<pd.Timestamp(d)]; m_=ma[ma.index<pd.Timestamp(d)]
        return bool(s_.iloc[-1]>m_.iloc[-1]) if len(m_.dropna()) else True
    N['spx_up']=[spx_up(d) for d in N.signal]
    return N
def nh_trades(N,exitcol='f1_a20_t20',use_mkt=True):
    m=(N.sc>=60)&(N.rev!=-1)&(N.rs_pct>=50)&(N.ss<4)&(~N.alert)&N[f'{exitcol}_ret'].notna()
    if use_mkt: m&=(N.nb30<=430)&N.spx_up
    x=N[m]
    return pd.DataFrame(dict(code=x.code,signal=x.signal,entry=x.entry,exit=x[f'{exitcol}_exit'],ret=x[f'{exitcol}_ret']/100 if x[f'{exitcol}_ret'].abs().max()>3 else x[f'{exitcol}_ret'],prio=x.sc,side='新高値',cost=0.002,tv20=x.tv20*1e8))
# ---------- IRトレード
def ir(om_min=0.046,cap_max=700,stop=0.10,hold=60):
    E=pd.read_csv(os.environ.get('IR_EV','backtest/ir_events.csv.gz'),dtype={'code':str})
    S=fund_series(); last={}; out=[]
    tp50=TPX.rolling(50).mean()
    for ev in E.sort_values('rdate').to_dict('records'):
        if not ir_rules.good_news(ev): continue
        if not (ev['day']>=0.05 and ev['clv']>=0.7 and ev['pre20']<=0.30 and ev['tv20']>=3e7): continue
        rd=ev['rdate']; code=ev['code']
        v=fval(S,code,(pd.Timestamp(rd)-pd.Timedelta(days=1)).strftime('%Y-%m-%d'))
        om=v[3] if v else None; sh=v[4] if v else None
        cap=sh*ev['close']/1e8 if sh else None
        if cap is not None and cap>cap_max: continue
        if om is not None and om<om_min: continue
        tq=TPX[TPX.index<pd.Timestamp(rd)]
        if len(tq)>=50 and not (tq.iloc[-1]>tq.tail(50).mean()): continue
        if code in last and (pd.Timestamp(rd)-pd.Timestamp(last[code])).days<90: continue
        a=arr(code); i=a['i'].get(rd)
        if i is None or i+1>=len(a['c']): continue
        e=i+1; r,ix=fixed_exit(a,e,a['o'][e],stop=stop,hold=hold)
        last[code]=rd
        out.append(dict(code=code,signal=rd,entry=a['d'][e],exit=a['d'][ix],ret=r,prio=ev['day'],side='IR',cost=0.002,tv20=ev['tv20'],cap=cap,om=om))
    return pd.DataFrame(out)
