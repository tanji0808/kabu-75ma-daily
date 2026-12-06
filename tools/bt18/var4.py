exec(open('/home/claude/bt18/common.py').read())
exec(open('/home/claude/bt18/var3.py').read().split("run('土台")[0].split("\n",1)[1])
w=pd.read_csv('/home/claude/k18/backtest/margin_pl.csv.gz',parse_dates=['Date']).set_index('Date')['rate2']; w.index=w.index+pd.Timedelta(days=6)
print(w.resample('YE').min().round(1).to_string())
for k in A: A[k]['mpl']=prior(w,A[k].entry if k!='GD' else A[k].signal)
def runc(name,f):
    S={}
    for k,v in A.items():
        m=np.ones(len(v)); cx=np.ones(len(v)); b=BASE(k,v)
        if 'mult' in b: m=m*b['mult']
        e=f(k,v)
        if 'mult' in e: m=m*e['mult']
        if 'capx' in e: cx=e['capx']
        S[k]=v.assign(mult=m,capx=cx)
    r,t,y=sim(S,1.5e7,PUSE,UN,lev=1.3,cap_per=3e6,short=SH0)
    print(f'{name:36s}',{a:r[a] for a in ('計','落込','期1_08_13','期2_14_19','期3_20_26','負け年','最悪年','RB','金利')},flush=True); return r,t,y
runc('土台',lambda k,d:{})
for th in (-5,-10,-15):
    runc(f'評価損益{th}%以下でRB枠2倍',lambda k,d,th=th:{'capx':np.where((d.mpl<=th).values,2.0,1.0)} if k=='RB' else {})
r,t,y=runc('評価損益-10%以下でRB枠2倍',lambda k,d:{'capx':np.where((d.mpl<=-10).values,2.0,1.0)} if k=='RB' else {})
pickle.dump((r,t,y),open(D18+'v4_personal.pkl','wb'))
print((y/1e4).round().to_string())
