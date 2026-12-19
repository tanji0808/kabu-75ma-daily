import pandas as pd,numpy as np,pickle
P=pickle.load(open('/home/claude/jqp/prices.pkl','rb'))
T=pd.read_pickle('/home/claude/pre/ma75slow.pkl'); N=15
def rule(c,o,d1,u1,e,buy,width,slow=True):
    stop=None
    for j in range(e,min(len(c),e+120)):
        if stop is None:
            if c[j]<d1[j]: return j
            if c[j]>=buy+width: stop=buy+width
            elif slow and j-e>=N: return j
        else:
            if c[j]<stop: return j
            if c[j]>u1[j]: stop=max(stop,u1[j])
    return None
R=[]
for q in T.itertuples():
    df=P[q.code]; c=df.Close.values.astype(float); o=df.Open.values.astype(float); D=df.index
    m75=df.Close.rolling(75).mean().values; m25=df.Close.rolling(25).mean(); sd=df.Close.rolling(25).std(ddof=0); d1=(m25-sd).values; u1=(m25+sd).values
    e=D.get_loc(q.entry); buy=o[e]; t=e-1
    width=buy-d1[t] if d1[t]<buy else buy*0.03
    ex=rule(c,o,d1,u1,e,buy,width)
    if ex is None or ex+2>=len(c): continue
    st2=q.st2==q.st2 and q.st2<=ex-e
    kind='15日切り' if (not st2 and ex-e>=N and c[ex]>=d1[ex]) else ('損切り(−1σ)' if not st2 else '②以上で終わり')
    # 持ち続けた場合（元の今のルール）
    hold=q.ret
    # 売ったあと60営業日以内に、終値が75日線を下から上に抜けた日→翌朝買う（条件なし）
    re=None
    for k in range(ex+1,min(len(c)-1,ex+61)):
        if c[k]>m75[k] and c[k-1]<=m75[k-1]: re=k; break
    rr=None; rd=None
    if re is not None and re+1<len(c):
        e2=re+1; b2=o[e2]
        if b2>0:
            w2=b2-d1[re] if d1[re]<b2 else b2*0.03
            x2=rule(c,o,d1,u1,e2,b2,w2)
            if x2 is not None and x2+1<len(c): rr=o[x2+1]/b2-1-0.002; rd=x2+1-e2
    R.append(dict(kind=kind,first=o[ex+1]/buy-1-0.002,hold=hold,re=re is not None,rr=rr,rd=rd,big=hold>=0.1,abv=c[ex]>m75[ex]))
X=pd.DataFrame(R)
for k,s in X.groupby('kind'):
    r=s[s.rr.notna()]
    print(f'{k:12s} {len(s)}件：60日以内にまた75日線を上に抜けた {len(r)}件（{len(r)/len(s)*100:.0f}%）→ 買い直すと1回 {r.rr.mean()*100:+.2f}% 勝率{(r.rr>0).mean()*100:.0f}% 平均{r.rd.mean():.1f}日')
s=X[X.kind=='15日切り']; print(' 15日切りのとき終値がまだ75日線より上だった',round(s.abv.mean()*100),'%')
b=s[s.big]; print(f' 持てば+10%以上だった{len(b)}件：買い直せた {b.rr.notna().sum()}件・買い直し1回 {b.rr.mean()*100:+.2f}%（持ち続けたら {b.hold.mean()*100:+.2f}%）')
print(f' 15日切り全体：持ち続け {s.hold.mean()*100:+.2f}% ／ 切った {s["first"].mean()*100:+.2f}% ／ 切った＋買い直しの合計 {(s["first"]+s.rr.fillna(0)).mean()*100:+.2f}%')
print('参考：今の75日線の候補の平均 1回 +0.51%')
