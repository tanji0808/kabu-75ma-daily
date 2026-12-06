exec(open('/home/claude/bt18/methods.py').read())
import time
t=time.time(); K=kr(); print('KR',len(K),round(K.ret.mean()*100,2),round((K.ret>0).mean()*100), time.time()-t)
t=time.time(); I=ipo(); print('IPO',len(I),round(I.ret.mean()*100,2),round((I.ret>0).mean()*100),time.time()-t); I.to_pickle('ipo.pkl')
print(I.groupby(I.signal.str[:4]).ret.agg(['size','mean']).round(3).T.to_string())
t=time.time(); G,cnt=gd(); print('GD',len(G),round(G.ret.mean()*100,2),time.time()-t); G.to_pickle('gd.pkl'); K.to_pickle('kr.pkl')
print(G.groupby(G.signal.str[:4]).ret.agg(['size','mean']).round(3).T.to_string())
