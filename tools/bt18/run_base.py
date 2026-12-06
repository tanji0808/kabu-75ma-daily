exec(open('/home/claude/bt18/pool.py').read())
S=load_src(); SH=pd.read_pickle(D18+'short.pkl')
r,t,y=sim(S,1.5e7,PUSE,UN,lev=1.3,cap_per=3e6,short=SH); print('個人 18年',r); print((y/1e4).round().to_string())
pickle.dump((r,t,y),open(D18+'base_personal.pkl','wb'))
SC=load_src('f21_a25_t20')
CU={'IR':0.05,'IPO':0.05,'新高値':0.04,'KR':0.20,'RB':0.09}
r2,t2,y2=sim(SC,5e7,['IR','IPO','新高値','KR','RB'],CU,liq=0.05); print('法人 18年',r2); print((y2/1e4).round().to_string())
pickle.dump((r2,t2,y2),open(D18+'base_corp.pkl','wb'))
