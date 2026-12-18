import pandas as pd,numpy as np
T=pd.read_pickle('/home/claude/pre/ma75slow.pkl'); T['y']=T.entry.dt.year
def apply(N,cond):
    r=[];d=[]
    for q in T.itertuples():
        if q.days>N+0 and cond(q,N):
            r.append(q.opath[N+1]-0.002); d.append(N+1)
        else: r.append(q.ret); d.append(q.days)
    return np.array(r),np.array(d)
def slot(r,d,K=5):
    # 空いた枠で次の合図を買う（同じ日の合図は出来高倍率の大きい順）。お金はK等分
    ent=T.entry.values; ex_idx=[]
    import heapq
    eq=1.0; cash=1.0; openp=[]; n=0
    days=pd.DatetimeIndex(sorted(set(T.entry)|set(T.exit)))
    order=T.assign(r=r,d=d).sort_values(['entry','vr'],ascending=[True,False])
    # 売り日は「買い日＋d営業日」を近似：元の売り日を使い、早く切ったものは entry から d 本目の営業日
    for q in order.itertuples():
        while openp and openp[0][0]<=q.entry:
            _,a,rr=heapq.heappop(openp); cash+=a*(1+rr)
        if len(openp)<K:
            tot=cash+sum(a for _,a,_ in openp); a=min(cash,tot/K)
            cash-=a; heapq.heappush(openp,(q.xd,a,q.r)); n+=1
    while openp:
        _,a,rr=heapq.heappop(openp); cash+=a*(1+rr)
    return cash,n
import pickle
P=pickle.load(open('/home/claude/jqp/prices.pkl','rb'))
def xdate(code,entry,d):
    D=P[code].index; i=D.get_loc(entry); return D[min(i+d,len(D)-1)]
def run(lab,r,d):
    T['r']=r; T['d']=d; T['xd']=[xdate(c,e,k) for c,e,k in zip(T.code,T.entry,d)]
    o=T.assign(r=r,d=d)
    per=lambda a,b:o[(o.y>=a)&(o.y<b)].r.mean()*100
    res=[]
    for K in (3,5,10):
        T2=T.copy()
        globals()['T']=T2
        e,n=slot(r,d,K); res.append(f'{K}枠 {e:.2f}倍({n}回)')
    print(f'{lab:28s} 1回{o.r.mean()*100:+.2f}% 勝率{(o.r>0).mean()*100:.0f}% 平均{o.d.mean():.1f}日 1日{o.r.sum()/o.d.sum()*100:+.3f}% 3期間{per(2008,2014):+.2f}/{per(2014,2020):+.2f}/{per(2020,2027):+.2f}  '+' '.join(res))
run('今のルール',T.ret.values,T.days.values)
st=lambda N:(lambda q,N_: not (q.st2==q.st2 and q.st2<=N_))
for N in (10,12,15,20,25,30):
    r,d=apply(N,st(N)); run(f'{N}日で②に届かなければ切る',r,d)
for N,x in ((15,0.0),(15,0.03),(20,0.0),(20,0.03),(20,0.05)):
    r,d=apply(N,lambda q,N_,x=x: q.path[N_]<x); run(f'{N}日目で+{int(x*100)}%未満なら切る',r,d)
