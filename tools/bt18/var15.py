exec(open('/home/claude/bt18/shorts.py').read().split("if __name__=='__main__' or True:")[0])
import short_bw2_backtest as b2
T0=pd.read_pickle('/home/claude/bt18/short_cand.pkl')
for rule in ('lk25','lk25c','lock'):
    rows=[]
    for x in T0.itertuples():
        df=P[x.code]; i=arr(x.code)['i'][x.signal]
        y=b2.simulate(x.code,df,i,rule,{})
        if y['why'].startswith('保有中'): continue
        rows.append(dict(code=x.code,signal=x.signal,entry=y['entry_date'],exit=y['exit_date'],ret=y['pnl']/max(y['notional'],1),score=x.score,lot=x.lot))
    T=pd.DataFrame(rows).sort_values(['entry','score'],ascending=[True,False]); op=[];tk=[]
    for r in T.itertuples():
        op=[q for q in op if q[1]>r.entry]
        if len(op)>=10 or sum(q[2] for q in op)+r.lot>1e7*1.0001 or any(q[0]==r.code for q in op): continue
        op.append((r.code,r.exit,r.lot)); tk.append(r._asdict())
    S_=pd.DataFrame(tk); S_['net']=S_.lot*S_.ret-S_.lot*0.002; S_['amt']=S_.lot; S_['side']='空売り'; S_.to_pickle(f'/home/claude/bt18/short_{rule}.pkl')
    yy=S_.groupby(pd.cut(S_.exit.str[:4].astype(int),[2007,2013,2019,2026])).net.sum()/1e4
    print(rule,len(S_),round(S_.net.sum()/1e4),yy.round().tolist(),flush=True)
