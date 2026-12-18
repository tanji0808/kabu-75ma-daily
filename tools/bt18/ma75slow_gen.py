# 2026-12-18：75日線（空いたお金）の売買の「ダラダラ」を途中で切れるかの検証用。今のルール（PBR<1.07・配当2.3%以上・業種比PER<0.95）で
# 合図を出し、買ってからの毎日の終値の道のりと、今のルール（①−1σ→②利益確保→③+1σ引き上げ）での売り日を保存する（期限なし・最大500日）
import pandas as pd,numpy as np,pickle
P=pickle.load(open('/home/claude/jqp/prices.pkl','rb'))
U=set(pd.read_csv('universe.csv',dtype=str).iloc[:,0])
V=pd.read_pickle('val.pkl')
def rsi(c,n=14):
    d=c.diff(); u=d.clip(lower=0).ewm(alpha=1/n,adjust=False).mean(); v=(-d.clip(upper=0)).ewm(alpha=1/n,adjust=False).mean(); return 100-100/(1+u/v)
def vget(k,code,d):
    M=V[k]
    if code not in M.columns: return np.nan
    i=M.index.searchsorted(d,side='right')-1
    return M[code].values[i] if i>=0 else np.nan
L=[]
for code in U:
    df=P.get(code)
    if df is None or len(df)<120: continue
    c=df.Close; o=df.Open; v=df.Volume
    m75=c.rolling(75).mean(); m25=c.rolling(25).mean(); sd=c.rolling(25).std(ddof=0); d1=(m25-sd).values; u1=(m25+sd).values
    sig=(c>m75)&(c.shift(1)<=m75.shift(1))&(v.rolling(20).mean()>=5e5)&(c/c.shift(5)-1<=0.03)&(rsi(c)<=60)
    C=c.values;O=o.values;D=df.index;M75=m75.values;Vv=v.values;v20=v.rolling(20).mean().values
    for t in np.where(sig.values)[0]:
        if t+1>=len(C) or D[t]<pd.Timestamp('2008-05-01'): continue
        pbr,dy,pr=vget('PBR',code,D[t]),vget('DY',code,D[t]),vget('PREL',code,D[t])
        if not (pbr<1.07 and dy>=2.3 and pr<0.95): continue
        e=t+1; buy=O[e]
        if not buy>0: continue
        width=buy-d1[t] if d1[t]<buy else buy*0.03; stop=None; ex=None; st2=None
        for j in range(e,min(len(C),e+500)):
            if stop is None:
                if C[j]<d1[j]: ex=j; break
                if C[j]>=buy+width: stop=buy+width; st2=j-e
            else:
                if C[j]<stop: ex=j; break
                if C[j]>u1[j]: stop=max(stop,u1[j])
        if ex is None or ex+1>=len(C): continue
        xi=ex+1; px=O[xi] if O[xi]>0 else C[ex]
        n=xi-e
        L.append(dict(code=code,signal=D[t],entry=D[e],exit=D[xi],ret=px/buy-1-0.002,days=n,st2=st2,
             path=(C[e:xi+1]/buy-1).astype('float32'),opath=(O[e:xi+2]/buy-1).astype('float32'),
             m75p=(C[e:xi+1]/M75[e:xi+1]-1).astype('float32'),volx=(Vv[e:xi+1]/np.maximum(v20[t],1)).astype('float32'),
             vr=Vv[t]/max(v20[t-1],1)))
T=pd.DataFrame(L).sort_values('entry').reset_index(drop=True); T.to_pickle('/home/claude/pre/ma75slow.pkl')
print(len(T),'件 平均',round(T.ret.mean()*100,2),'% 勝率',round((T.ret>0).mean()*100),'% 平均日数',round(T.days.mean(),1),'中央',T.days.median())
print(T.days.describe().round(1).to_string())
