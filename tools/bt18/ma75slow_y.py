import pandas as pd,numpy as np
T=pd.read_pickle('/home/claude/pre/ma75slow.pkl'); T['y']=T.entry.dt.year
N=15
cut=[(q.days>N) and not (q.st2==q.st2 and q.st2<=N) for q in T.itertuples()]
T['cut']=cut
T['r15']=[q.opath[N+1]-0.002 if c else q.ret for q,c in zip(T.itertuples(),cut)]
T['d15']=np.where(T.cut,N+1,T.days)
g=T.groupby('y').agg(n=('ret','size'),cut=('cut','sum'),base=('ret','sum'),new=('r15','sum'),bd=('days','sum'),nd=('d15','sum'))
g['今1日%']=(g.base/g.bd*100).round(3); g['15日1日%']=(g.new/g.nd*100).round(3); g['差(合計%)']=((g.new-g.base)*100).round(1); g['空いた日数']=g.bd-g.nd
print(g[['n','cut','今1日%','15日1日%','差(合計%)','空いた日数']].to_string())
print('切られたもの',T.cut.sum(),'件：切った値段',round(T[T.cut].r15.mean()*100,2),'% ／ 持ち続けたら',round(T[T.cut].ret.mean()*100,2),'%・持ち続けた日数',T[T.cut].days.mean().round(1),'→',N+1)
X=T[T.cut]; print('  持ち続けたら+10%以上になったもの',(X.ret>=0.1).sum(),'件',' -5%以下',(X.ret<=-0.05).sum(),'件')
