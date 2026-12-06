exec(open('/home/claude/bt18/pool.py').read())
r,t,y=pickle.load(open(D18+'final3_personal.pkl','rb'))
t=t.copy(); t['side']=t.side.replace({'GD':'窓あけ下げ','TM':'月末月初'})
SP=None
us=np.zeros(len(DAYS)); n=np.zeros(len(DAYS)); DV=DAYS.values
for q in t[t.side!='空売り'].itertuples():
    i=np.searchsorted(DV,np.datetime64(q.entry)); j=np.searchsorted(DV,np.datetime64(q.exit)); us[i:max(j,i+1)]+=q.amt; n[i:max(j,i+1)]+=1
it=pd.Series(-np.maximum(us-1.5e7,0)*0.028/250,index=DAYS); mi=it.groupby(DAYS.strftime('%Y-%m')).sum()
I=pd.DataFrame({'code':'','signal':[m+'-28' for m in mi.index],'entry':[m+'-28' for m in mi.index],'exit':[m+'-28' for m in mi.index],'ret':np.nan,'net':mi.values,'amt':np.nan,'side':'信用の金利'})
T=pd.concat([t,I[I.net<0]],ignore_index=True)
rr={'計':r['計'],'年率%':r['計']/1500/18.55*100,'落込':r['落込'],'負け年':r['負け年'],'期1':r['期1_08_13'],'期2':r['期2_14_19'],'期3':r['期3_20_26'],'同時(平均)':n.mean(),'同時(最大)':n.max()}
T.to_pickle('/home/claude/btpage/t.pkl'); pd.Series(rr).to_pickle('/home/claude/btpage/r.pkl'); print(rr)
