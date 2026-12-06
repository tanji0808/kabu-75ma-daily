"""今の手法の候補と売買の結果（18年）。それぞれ code, signal, entry, exit, ret, prio, side, cost を返す。"""
exec(open('/home/claude/bt18/base.py').read())
import short_rel_pit as sp, short_candidates as sc
FINS=None
def fins():
    global FINS
    if FINS is None: FINS=sp.load_fins()
    return FINS
U=[c for c in pd.read_csv('/home/claude/bt18/universe.csv',dtype=str).code] if os.path.exists('/home/claude/bt18/universe.csv') else None

# ---------- 権利取り前（TOPIX連動ETF 1306）
def kr(days=10):
    a=arr('1306'); out=[]
    for y in range(2008,2027):
        for m in (3,9):
            md=[d for d in TDS if d[:7]==f'{y}-{m:02d}']
            if len(md)<5: continue
            off=3 if f'{y}-{m:02d}'<'2019-07' else 2      # 権利付き最終日：2019年7月までは月末の3営業日前、それ以降は2営業日前
            last=md[-off]; i_last=TDI[last]; buy=TDS[i_last-days]
            if buy not in a['i'] or last not in a['i'] or buy<'2008-05-07': continue
            r=a['c'][a['i'][last]]/a['c'][a['i'][buy]]-1
            out.append(dict(code='1306',signal=buy,entry=buy,exit=last,ret=r,prio=0,side='KR',cost=0.001))
    return pd.DataFrame(out)

# ---------- リバウンド
def rb(tp_dev=-0.10,limit=0.03,stop=0.10,hold=3,codes=None):
    nb=nh_daily_count()
    t1=(TPX/TPX.shift(1)-1)
    out=[]
    for code in (codes or U):
        if code not in P: continue
        a=arr(code); c,o,h,l,v=a['c'],a['o'],a['h'],a['l'],a['v']; n=len(c)
        if n<60: continue
        s=pd.Series(c); m25=s.rolling(25).mean().to_numpy(); tv20=pd.Series(c*v).rolling(20).mean().to_numpy()
        dev=c/m25-1; drop5=np.r_[np.full(5,np.nan),c[5:]/c[:-5]-1]
        rng=h-l; clv=np.where(rng>0,(c-l)/np.where(rng>0,rng,1),np.nan)
        idx=np.where((dev<=-0.20)&(drop5<=-0.20)&(clv<0.3)&(tv20>=1e8))[0]
        for t in idx:
            if t<30 or t+1>=n: continue
            d=a['d'][t]
            if nb.get(d,0)<2 and d>='2008-06-01': pass
            b5=sum(nb.get(x,0) for x in TDS[max(0,TDI.get(d,0)-4):TDI.get(d,0)+1]) if d in TDI else 0
            if b5<2 and d>='2009-06-01': continue           # 直近5日に新高値ブレイクが2件未満は見送り（2009年5月までは新高値が数えられないので判定しない）
            tt=t1.get(pd.Timestamp(d))
            if tt is not None and tt==tt and tt<-0.01: continue   # TOPIXが−1%より下げた日は見送り
            e=t+1; lim=c[t]*(1-limit)
            if o[e]<=lim: ent=o[e]
            elif l[e]<=lim: ent=lim
            else: continue
            tgt=m25[t]*(1+tp_dev)
            # 買った日：寄りで買えた時は日中の損切り・利確も判定。指値で買えた時は損切りだけ判定（同じ日の利確は見ない）
            res=None
            for k in range(hold):
                i=e+k
                if i>=n: res=(c[n-1]/ent-1,n-1); break
                sl=ent*(1-stop); tg=max(tgt,ent*1.001)
                if k>0:
                    if o[i]<=sl: res=(o[i]/ent-1,i); break
                    if o[i]>=tg: res=(o[i]/ent-1,i); break
                if l[i]<=sl: res=(-stop,i); break
                if (k>0 or o[e]<=lim) and h[i]>=tg: res=(tg/ent-1,i); break
                if k==hold-1: res=(c[i]/ent-1,i)
            r,ix=res
            out.append(dict(code=code,signal=d,entry=a['d'][e],exit=a['d'][ix],ret=r,prio=-dev[t],side='RB',cost=0.002,dev=dev[t]))
    return pd.DataFrame(out)

# ---------- 新高値ブレイクの件数（日ごと。リバウンド・新高値の過熱判定に使う）
_NB=None
def nh_daily_count():
    global _NB
    if _NB is None:
        f='/home/claude/k18/backtest/newhigh_candidates_11y.csv.gz'
        if os.path.exists(f):
            x=pd.read_csv(f,usecols=['signal']); _NB=x.signal.value_counts().to_dict()
        else: _NB={}
    return _NB

# ---------- 窓あけ下げ（急落の朝のあと5営業日）
def gd(gap_th=-0.05,dev_th=-0.05,tv_th=1e8,crash_n=20,win=5,tp=0.10,stop=0.10,codes=None):
    F=fins(); W=[]
    for code in (codes or U):
        if code not in P: continue
        a=arr(code); c,o,h,l,v=a['c'],a['o'],a['h'],a['l'],a['v']; n=len(c)
        if n<60: continue
        m25=pd.Series(c).rolling(25).mean().to_numpy(); tv20=pd.Series(c*v).rolling(20).mean().shift(1).to_numpy()
        ds=sorted(str(r['DiscDate'])[:10] for r in F.get(code,[]) if 'FinancialStatements' in str(r.get('DocType')))
        for t in range(30,n):
            dv=c[t-1]/m25[t-1]-1
            if not (dv<=dev_th and tv20[t]>=tv_th): continue
            g=o[t]/c[t-1]-1
            if g>gap_th: continue
            d=a['d'][t]; j=bisect.bisect_right(ds,d)
            if j and (pd.Timestamp(d)-pd.Timestamp(ds[j-1])).days<=3: continue   # 決算発表から3日以内は除く
            W.append((d,code,g,t))
    W=pd.DataFrame(W,columns=['date','code','gap','t'])
    cnt=W.groupby('date').size()
    ok=set(d for d in cnt.index if d in TDI and any(cnt.get(x,0)>=crash_n for x in TDS[max(0,TDI[d]-win):TDI[d]]))
    W=W[W.date.isin(ok)]
    out=[]
    for x in W.itertuples():
        a=arr(x.code); r,ix=fixed_exit(a,x.t,a['o'][x.t],stop=stop,tp=tp,hold=2)
        out.append(dict(code=x.code,signal=x.date,entry=x.date,exit=a['d'][ix],ret=r,prio=-x.gap,side='GD',cost=0.002))
    return pd.DataFrame(out), cnt

# ---------- IPOセカンダリー
def ipo_list():
    h=pd.read_csv('data/jq/master_history.csv.gz',dtype=str)
    h=h[h.MktNm.fillna('').str.contains('プライム|スタンダード|グロース|一部|二部|マザーズ|JASDAQ|ＪＡＳＤＡＱ')]
    first=h.sort_values('Date').drop_duplicates('Code')
    first=first[first.Date>h.Date.min()]
    return set(first.Code.str[:4])
def ipo(stop=0.10,tp=0.30,hold=120):
    F=fins(); MA=load_alert(); cand=ipo_list(); out=[]
    th=TPX.rolling(250).max()
    for code in cand:
        if code not in P: continue
        a=arr(code); c,o,h,l,v=a['c'],a['o'],a['h'],a['l'],a['v']; n=len(c)
        if a['d'][0]<'2008-05-20' or n<12: continue
        hm=np.maximum.accumulate(h)
        for L in range(10,min(251,n-1)):
            if not (c[L]>hm[L-1] and c[L-1]<=hm[L-2]): continue
            pi=int(np.argmax(h[:L]))
            if L-pi<5: continue
            tv20=np.mean((c*v)[max(0,L-19):L+1])
            d=a['d'][L]
            if tv20<1.43e8 or alerted(MA,code,d): continue
            if (c[L]/c[max(0,L-60)]-1)*100>=58: continue
            recs=[r for r in F.get(code,[]) if r['DiscDate']<=d]
            stm=[r for r in recs if 'FinancialStatements' in str(r['DocType'])]
            dsince=(pd.Timestamp(d)-pd.Timestamp(stm[-1]['DiscDate'])).days if stm else None
            tp_=TPX.asof(pd.Timestamp(d)); tpx_new=bool(tp_>=th.asof(pd.Timestamp(d))*0.97)
            dd=(l[:L+1].min()/hm[L]-1)*100
            p_=int(dd>-43.8)+int(dsince is not None and dsince<=21)+int(L-pi>=21)+int(not tpx_new)
            if p_<2: continue
            e=L+1; r,ix=fixed_exit(a,e,o[e],stop=stop,tp=tp,hold=hold)
            out.append(dict(code=code,signal=d,entry=a['d'][e],exit=a['d'][ix],ret=r,prio=p_,side='IPO',cost=0.003,tv20=tv20))
    return pd.DataFrame(out)

# ---------- 信用取引の注意・日々公表
_AL=None
def load_alert():
    global _AL
    if _AL is None:
        x=pd.read_csv('data/jq/margin_alert.csv.gz',dtype=str,usecols=['PubDate','Code'])
        x['c4']=x.Code.str[:4]; _AL={c:sorted(g.PubDate.tolist()) for c,g in x.groupby('c4')}
    return _AL
def alerted(MA,code,d,days=8):
    v=MA.get(code)
    if not v: return False
    lo=(pd.Timestamp(d)-pd.Timedelta(days=days)).strftime('%Y-%m-%d')
    i=bisect.bisect_left(v,lo); return i<len(v) and v[i]<=d
