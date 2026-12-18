import pandas as pd,numpy as np
T=pd.read_pickle('/home/claude/pre/ma75slow.pkl'); T['y']=T.entry.dt.year
base_pd=T.ret.sum()/T.days.sum()*100
print(f'全体 {len(T)}件 1回平均{T.ret.mean()*100:+.2f}% 平均{T.days.mean():.1f}日 1日あたり{base_pd:+.3f}%')
print('②に上がった割合',round(T.st2.notna().mean()*100),'%  ②に上がった日（中央）',T.st2.median())
for lab,s in (('②に上がった',T[T.st2.notna()]),('②に上がらず終わった',T[T.st2.isna()])):
    print(f'  {lab} {len(s)}件 平均{s.ret.mean()*100:+.2f}% 日数{s.days.mean():.1f}')
for N in (3,5,10,15,20,30):
    A=T[T.days>N].copy()   # N日目の終値の時点でまだ持っている
    A['rN']=A.path.apply(lambda p:p[N]); A['oN']=A.opath.apply(lambda p:p[N+1])
    A['stage2']=A.st2.notna()&(A.st2<=N)
    A['rem']=(1+A.ret+0.002)/(1+A.oN)-1-0.0   # 翌朝の寄りから最後まで
    A['remd']=A.days-N-1
    print(f'\n== 買って{N}日目の終値でまだ持っているもの {len(A)}件（全体の{len(A)/len(T)*100:.0f}%）')
    for lab,s in (('②に上がっていない',A[~A.stage2]),('②以上',A[A.stage2])):
        print(f'  {lab} {len(s)}件：このあと持つと平均{s.rem.mean()*100:+.2f}%（あと{s.remd.mean():.1f}日・1日{ s.rem.sum()/max(s.remd.sum(),1)*100:+.3f}%）')
    A['b']=pd.cut(A.rN,[-1,-0.03,0,0.03,0.06,0.1,9])
    g=A.groupby('b',observed=True).agg(n=('rem','size'),rem=('rem','mean'),d=('remd','mean'),fin=('ret','mean'))
    g['rem']=(g.rem*100).round(2); g['fin']=(g.fin*100).round(2); g['d']=g.d.round(1)
    print('  N日目までの損益で分けると（このあと持った場合の平均・残り日数・最後の損益）'); print(g.to_string())
