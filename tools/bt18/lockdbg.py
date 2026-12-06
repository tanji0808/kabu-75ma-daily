exec(open("/home/claude/bt18/lock.py").read().split("V={")[0])
r,t,yy=sim4(S,1e7,useP,unP,lev=1.3,cap_per=1e7,liq=0.02,short=sh,side_cap={'RB':0.30,'GD':0.40})
G=ugain(t)/1e7
print('全期間 最大',round(G.max()*100,1),'% 2018以降 最大',round(G[DAYS>='2018-02-02'].max()*100,1),'%')
print((G.groupby(G.index.year).max()*100).round(1).to_string())
print('5%以上の日数(2018〜)',int((G[DAYS>='2018-02-02']>=0.05).sum()))
LAST['t']=t; us=_usof(t)
h=mk(0.15,0.10,0.5); a=base_hedge(us,1e7); b=h(us,1e7)
print('差',round((b-a).sum()/1e4),'万')
G=ugain(t)/1e7; gv=G.shift(1).fillna(0).values; print('gv>=.15',(gv>=0.15).sum(), 'ON0', ON0.dtype, ON0.sum(), 'OK',OK.dtype,OK.sum())
st=np.zeros(len(DAYS),bool); a_=False; onv=ON0.values
for i in range(len(DAYS)):
    if onv[i]: a_=False
    elif not a_ and gv[i]>=0.15: a_=True
    elif a_ and gv[i]<0.10: a_=False
    st[i]=a_
print('st',st.sum()); add=-(0.5*G.shift(1).clip(lower=0)).where(pd.Series(st,index=DAYS),0)*OK; print('add',add.abs().sum()/1e4, (add*r16).sum())
