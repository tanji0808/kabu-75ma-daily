import pandas as pd,numpy as np
N=pd.read_pickle('nh_full.pkl')
c=dict(pbr=(N.pbr<1.07)*20, rank=(N['rank']>=6)*20, tpx=(N.tpx_new==1)*15 if N.tpx_new.dtype!=bool else N.tpx_new*15, dy=(N.dy>=2.3)*10, per=(N.per_rel<0.95)*10, srv=(N.srv<40.6)*10, ds=(N.dsince<=10)*5, lsh=(N.lsh>=0.36)*5, low=(N.above_low>=60)*5)
s=sum(v.astype(float) for v in c.values())
print('一致率',(s==N.sc).mean()); print(pd.crosstab(s.round(),N.sc.round()).iloc[:8,:8])
for k in ['pbr','rank','tpx_new','dy','per_rel','srv','dsince','lsh','above_low']: print(k,N[k].describe()[['mean','50%']].round(3).tolist(), N[k].dtype)
