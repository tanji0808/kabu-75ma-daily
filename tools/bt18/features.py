"""手法の候補ごとに、合図の日の時点で分かっている特徴をたくさん付ける。"""
exec(open('/home/claude/bt18/common.py').read())
import bisect, glob
PP=pickle.load(open('/home/claude/jqp/prices.pkl','rb'))
exec(open('/home/claude/bt18/methods.py').read().split("# ---------- 権利取り前")[0].replace("exec(open('/home/claude/bt18/base.py').read())","exec(open('/home/claude/bt18/base.py').read())"))
MG=sc.margin_table()
# 売買内訳（銘柄ごと・日次 2015〜）
def load_bd():
    fs=sorted(glob.glob('/home/claude/jqb/markets__breakdown/*.csv.gz'))
    B=pd.concat([pd.read_csv(f,dtype={'Code':str},usecols=['Date','Code','LongSellVa','ShrtNoMrgnVa','MrgnSellNewVa','MrgnSellCloseVa','LongBuyVa','MrgnBuyNewVa','MrgnBuyCloseVa']) for f in fs])
    B['c4']=B.Code.str[:4]; B=B.sort_values(['c4','Date'])
    out={}
    for c,g in B.groupby('c4'):
        buy=g.LongBuyVa+g.MrgnBuyNewVa+g.MrgnBuyCloseVa; sell=g.LongSellVa+g.ShrtNoMrgnVa+g.MrgnSellNewVa+g.MrgnSellCloseVa
        r=lambda x,y:(x.rolling(5).sum()/y.rolling(5).sum()).values
        out[c]=(g.Date.tolist(),r(g.MrgnBuyNewVa,buy),r(g.ShrtNoMrgnVa+g.MrgnSellNewVa,sell),r(g.MrgnBuyCloseVa+g.MrgnSellCloseVa,buy+sell))
    return out
BD=load_bd(); print('売買内訳',len(BD))
# 決算発表予定日（2014〜）
ED=pd.concat([pd.read_csv(f,dtype={'Code':str},usecols=['PubDate','SchDate','Code']) for f in sorted(glob.glob('/home/claude/jqb/fins__earnings-date/*.csv.gz'))])
ED['c4']=ED.Code.str[:4]; EDG={c:g.sort_values('PubDate') for c,g in ED.groupby('c4')}
# 配当（権利落ち日）
DV=pd.concat([pd.read_csv(f,dtype={'Code':str},usecols=['PubDate','Code','ExDate']) for f in sorted(glob.glob('/home/claude/jqb/fins__dividend/*.csv.gz'))])
DV['c4']=DV.Code.str[:4]; DVG={c:g for c,g in DV.dropna(subset=['ExDate']).groupby('c4')}
# 業種
SECN=pd.read_csv('/home/claude/k18/data/jq/master_history.csv.gz',dtype=str).sort_values('Date').drop_duplicates('Code',keep='last')
SECM={c[:4]:s for c,s in zip(SECN.Code,SECN.S33Nm)}
# 市場の幅（日次）：200日線より上の割合・新高値/新安値・騰落
codes=[c for c in U if c in PP]
CL=pd.DataFrame({c:PP[c].Close for c in codes}).reindex(DAYS)
ab200=(CL>CL.rolling(200,min_periods=150).mean()).where(CL.notna()).mean(axis=1)
hi=CL.rolling(250,min_periods=200).max(); lo=CL.rolling(250,min_periods=200).min()
nh=(CL>=hi).sum(axis=1); nl=(CL<=lo).sum(axis=1); adv=(CL.pct_change()>0).sum(axis=1)-(CL.pct_change()<0).sum(axis=1)
BR=pd.DataFrame({'ab200':ab200,'nhnl':(nh-nl).rolling(10).mean(),'ad20':adv.rolling(20).sum()/CL.notna().sum(axis=1)})
SEC20=pd.DataFrame({s:CL[[c for c in codes if SECM.get(c)==s]].pct_change(20).median(axis=1) for s in set(SECM.get(c) for c in codes) if s})
T20=TPX.reindex(DAYS).pct_change(20)
def feats(d,col='signal',strict=False):
    rows=[]
    for x in d.itertuples():
        c=x.code; dd=getattr(x,col); f={}
        if c in PP:
            a=arr(c); i=bisect.bisect_right(a['d'],dd)-1-(1 if strict else 0)
            if i>=130:
                cc,hh,ll,vv=a['c'],a['h'],a['l'],a['v']
                f['ret5']=cc[i]/cc[i-5]-1; f['ret20']=cc[i]/cc[i-20]-1; f['ret60']=cc[i]/cc[i-60]-1; f['ret120']=cc[i]/cc[i-120]-1
                dlt=np.diff(cc[i-14:i+1]); up=dlt.clip(0).mean(); dn=(-dlt).clip(0).mean(); f['rsi']=100-100/(1+up/dn) if dn>0 else 100
                f['vratio']=vv[i]/vv[i-20:i].mean() if vv[i-20:i].mean()>0 else np.nan
                f['d52h']=cc[i]/hh[max(0,i-249):i+1].max()-1; f['d52l']=cc[i]/ll[max(0,i-249):i+1].min()-1
                f['dev75']=cc[i]/cc[i-74:i+1].mean()-1
                tr=np.maximum(hh[i-13:i+1],cc[i-14:i])-np.minimum(ll[i-13:i+1],cc[i-14:i]); f['atr']=tr.mean()/cc[i]
                f['logpx']=np.log10(cc[i])
                ds=pd.Timestamp(a['d'][i]); s=SECM.get(c)
                if s in SEC20 and ds in SEC20.index: f['sec20']=SEC20[s].get(ds)-T20.get(ds,np.nan)
                for k_ in BR.columns: f[k_]=BR[k_].get(ds,np.nan)
        g=MG.get(c)
        if g:
            j=bisect.bisect_right(g[0],dd)-1
            if j>=0:
                f['smr']=g[1][j]/g[2][j] if g[2][j]>0 else np.nan
                if j>=4 and g[1][j-4]>0: f['lchg4']=g[1][j]/g[1][j-4]-1
        b=BD.get(c)
        if b:
            j=bisect.bisect_left(b[0],dd)-1   # 前の日まで
            if j>=4: f['mbuy_new'],f['short_sell'],f['mclose']=b[1][j],b[2][j],b[3][j]
        e=EDG.get(c)
        if e is not None:
            ee=e[e.PubDate<=dd]; fut=ee[ee.SchDate>dd]
            if len(fut): f['to_earn']=(pd.Timestamp(fut.SchDate.min())-pd.Timestamp(dd)).days
        v=DVG.get(c)
        if v is not None:
            vv_=v[(v.PubDate<=dd)&(v.ExDate>dd)]
            if len(vv_): f['to_exdiv']=(pd.Timestamp(vv_.ExDate.min())-pd.Timestamp(dd)).days
        rows.append(f)
    return pd.concat([d.reset_index(drop=True),pd.DataFrame(rows)],axis=1)
if __name__=='__main__':
    S=load_src(); SHc=pd.read_pickle(D18+'short_cand.pkl')
    OUT={}
    for k,d in list(S.items())+[('空売り',SHc)]:
        if k=='KR': continue
        OUT[k]=add(addm(feats(d,strict=(k=='GD')),strict=(k=='GD')).drop(columns=['P'],errors='ignore')) if False else feats(d,strict=(k=='GD'))
        print(k,len(OUT[k]),flush=True)
    pickle.dump(OUT,open(D18+'feat_all.pkl','wb'))
