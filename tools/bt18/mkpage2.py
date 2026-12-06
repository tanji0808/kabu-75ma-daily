exec(open('/home/claude/bt18/pool.py').read())
O=pickle.load(open('simple_p1000.pkl','rb')); x,t,hp=O['個人']
t=t.copy(); t['side']=t.side.replace({'GD':'窓あけ下げ','TM':'月末月初'})
us=np.zeros(len(DAYS)); n=np.zeros(len(DAYS)); DV=DAYS.values
for q in t[t.side!='空売り'].itertuples():
    i=np.searchsorted(DV,np.datetime64(q.entry)); j=np.searchsorted(DV,np.datetime64(q.exit)); us[i:max(j,i+1)]+=q.amt; n[i:max(j,i+1)]+=1
it=pd.Series(-np.maximum(us-1e7,0)*0.028/250,index=DAYS); mi=it.groupby(DAYS.strftime('%Y-%m')).sum()
I=pd.DataFrame({'code':'','signal':[m+'-28' for m in mi.index],'entry':[m+'-28' for m in mi.index],'exit':[m+'-28' for m in mi.index],'ret':np.nan,'net':mi.values,'amt':np.nan,'side':'信用の金利'})
hp=pd.Series(np.asarray(hp,float),index=DAYS); mh=hp.groupby(DAYS.strftime('%Y-%m')).sum(); mh=mh[mh!=0]
G=pd.DataFrame({'code':'2516','signal':[m+'-28' for m in mh.index],'entry':[m+'-28' for m in mh.index],'exit':[m+'-28' for m in mh.index],'ret':np.nan,'net':mh.values,'amt':np.nan,'side':'2516'})
T=pd.concat([t,I[I.net<0],G],ignore_index=True)
xx=pd.Series(np.asarray(x,float),index=DAYS); eq=xx.cumsum(); y=xx.groupby(DAYS.year).sum()
P=lambda a,b:xx[(xx.index>=a)&(xx.index<b)].sum()/1e4
rr={'計':xx.sum()/1e4,'年率%':xx.sum()/1e7/18.55*100,'落込':(eq-eq.cummax()).min()/1e4,'負け年':int((y<0).sum()),'期1':P('2008','2014'),'期2':P('2014','2020'),'期3':P('2020','2027'),'同時(平均)':n.mean(),'同時(最大)':n.max()}
T.to_pickle('/home/claude/btpage/t.pkl'); pd.Series(rr).to_pickle('/home/claude/btpage/r.pkl'); print(rr, T.groupby('side').net.sum()/1e4)
