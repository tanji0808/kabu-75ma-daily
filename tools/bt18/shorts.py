exec(open('/home/claude/bt18/nh_ir.py').read())
import short_bw2_backtest as b2
V=pickle.load(open('/home/claude/bt18/val.pkl','rb'))
W_SHORT=[0.5,1,1.5,2,2]
def shorts(frgn_limit=-3.24,cap=1e7,mx=10):
    F=fins(); MG=sc.margin_table(); MA=load_alert()
    h=pd.read_csv('data/jq/master_history.csv.gz',dtype=str,usecols=['Date','Code','MrgnNm']); h['c4']=h.Code.str[:4]
    KIND={c:(g.Date.tolist(),g.MrgnNm.tolist()) for c,g in h.sort_values('Date').groupby('c4')}
    it=pd.read_csv('data/jq/investor_types.csv.gz'); it=it[it.Section=='TokyoNagoya'].sort_values('EnDate'); it['FrgnBal']=pd.to_numeric(it.FrgnBal,errors='coerce')
    it['f4']=it.FrgnBal.rolling(4).sum()/1e8
    def frgn4(d):
        x=it[it.PubDate<=d]; return x.f4.iloc[-1] if len(x) else None
    FS=V['FS']; tp=TPX
    out=[]
    for code in U:
        if code not in P or code not in FS.columns: continue
        df=P[code]; a=arr(code); c,v=a['c'],a['v']; n=len(c)
        if n<60: continue
        s=pd.Series(c); m25=s.rolling(25).mean(); sd=s.rolling(25).std(ddof=0); u1=(m25+sd).to_numpy()
        cross=np.r_[False,(c[:-1]>u1[:-1])&(c[1:]<u1[1:])]
        t_=tp.reindex(df.index).ffill().to_numpy()
        fsx=FS[code].reindex(df.index).to_numpy()
        cache={}
        for L in np.where(cross)[0]:
            if L<40 or L+1>=n or v[L]<200_000: continue
            walk=int((c[L-10:L]>u1[L-10:L]).sum())
            if walk<5: continue
            rel10=(c[L]/c[L-10]-1-(t_[L]/t_[L-10]-1))*100
            if not rel10<=-5 or not (fsx[L]>=1): continue
            d=a['d'][L]
            recs=[r for r in F.get(code,[]) if r['DiscDate']<=d]
            rev=sc.rev_flag(recs,d) if recs else 0
            if rev==1: continue
            sh=None
            for r in reversed(recs):
                if r['ShOutFY']==r['ShOutFY'] and r['ShOutFY']: sh=r['ShOutFY']-(r['TrShFY'] if r['TrShFY']==r['TrShFY'] else 0); break
            g=MG.get(code); lsh=lchg=None; fresh=False
            if g:
                j=bisect.bisect_right(g[0],d)-1
                if j>=0:
                    fresh=(pd.Timestamp(d)-pd.Timestamp(g[0][j])).days<=10
                    if sh: lsh=g[1][j]/sh*100
                    if j>=4 and g[1][j-4]>0: lchg=g[1][j]/g[1][j-4]-1
            if lsh is not None and lchg is not None and fresh and not (lsh>=1.0 and lchg<0.2): continue
            kd=KIND.get(code)
            if not kd: continue
            jk=bisect.bisect_right(kd[0],d)-1
            if jk<0 or kd[1][jk]!='貸借': continue
            f4=frgn4(d)
            if f4 is not None and f4<=frgn_limit: continue
            dev25=(c[L]/m25.iloc[L]-1)*100
            score=int(rel10<=-8)+int(rev==-1)+int(dev25>=3)+int(lsh is not None and lsh>=2.5)+int(alerted(MA,code,d))
            x=b2.simulate(code,df,L,'lk25',cache)
            if x['why'].startswith('保有中'): continue
            out.append(dict(code=code,signal=d,entry=x['entry_date'],exit=x['exit_date'],ret=x['pnl']/max(x['notional'],1),score=score,lot=W_SHORT[min(score,4)]*1e6))
    T=pd.DataFrame(out).sort_values(['entry','score'],ascending=[True,False])
    op=[];tk=[]
    for r in T.itertuples():
        op=[q for q in op if q[1]>r.entry]
        if len(op)>=mx or sum(q[2] for q in op)+r.lot>cap*1.0001 or any(q[0]==r.code for q in op): continue
        op.append((r.code,r.exit,r.lot)); tk.append(r._asdict())
    S_=pd.DataFrame(tk); S_['net']=S_.lot*S_.ret-S_.lot*0.002; S_['amt']=S_.lot; S_['side']='空売り'
    return T,S_
if __name__=='__main__' or True:
    import time; t=time.time()
    T,S_=shorts(); T.to_pickle('/home/claude/bt18/short_cand.pkl'); S_.to_pickle('/home/claude/bt18/short.pkl')
    print('候補',len(T),'取引',len(S_),round(S_.net.sum()/1e4),'万（1,000万規模）',time.time()-t)
    print((S_.groupby(S_.exit.str[:4]).net.sum()/1e4).round().to_string())
