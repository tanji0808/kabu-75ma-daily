import pandas as pd, numpy as np, pickle, sys
sys.path.insert(0,'/home/claude/bt18')
D18='/home/claude/bt18/'
TPX=pd.read_csv('/home/claude/k18/data/jq/topix.csv.gz',index_col='Date',parse_dates=True).C
DAYS=TPX.index[TPX.index>='2008-05-07']
def load_src(exitcol='f1_a20_t20'):
    exec(open('/home/claude/bt18/nh_ir.py').read().split('# ---------- 1株')[0].replace("exec(open('/home/claude/bt18/methods.py').read())",""),{}) if False else None
    import importlib
    N=pd.read_pickle(D18+'nh_full.pkl')
    if f'{exitcol}_ret' not in N:
        T=pd.read_csv('/home/claude/k18/backtest/nh_trail_freq.csv.gz',dtype={'code':str})
        N=N.merge(T[['code','signal',f'{exitcol}_ret',f'{exitcol}_exit']],on=['code','signal'],how='left')
    m=(N.sc>=60)&(N.rev!=-1)&(N.rs_pct>=50)&(N.ss<4)&(~N.alert)&N[f'{exitcol}_ret'].notna()&(N.nb30<=430)&N.spx_up
    x=N[m]; rr=x[f'{exitcol}_ret']; rr=rr/100 if rr.abs().max()>3 else rr
    NH=pd.DataFrame(dict(code=x.code,signal=x.signal,entry=x.entry,exit=x[f'{exitcol}_exit'],ret=rr,prio=x.sc,side='新高値',cost=0.002,tv20=x.tv20*1e8))
    S={'新高値':NH}
    for k,f in (('IPO','ipo'),('IR','ir'),('RB','rb'),('GD','gd'),('KR','kr')):
        S[k]=pd.read_pickle(D18+f+'.pkl')
    S['IPO']['side']='IPO'; S['GD']['tv20']=1e8
    return S
ORDER=('GD','KR','RB','IPO','新高値','IR')
def sim(S,C,use,unit,mx=None,lev=1.0,liq=None,rate=0.028,cap_per=1e12,short=None,minamt=0,start='2008-05-01'):
    mx=dict({'新高値':12,'IPO':10,'IR':20,'RB':10,'KR':1,'GD':10},**(mx or {})); B=C*lev; rows=[]
    for k in use:
        d=S[k]; d=d[d.signal>=start]
        a=np.full(len(d),unit[k]*B); a=np.minimum(a,cap_per if k!='KR' else 1e13)
        if liq is not None and k!='KR' and 'tv20' in d: a=np.minimum(a,d.tv20.fillna(np.inf).values*liq)
        if 'mult' in d.columns: a=np.minimum(a*d['mult'].fillna(1).values,cap_per if k!='KR' else 1e13)
        d=d.assign(amt=a); rows.append(d[(d.amt>minamt)])
    x=pd.concat(rows); x['o']=x.side.map({s:i for i,s in enumerate(ORDER)}); x=x.sort_values(['entry','o','prio'],ascending=[True,True,False])
    op=[]; tk=[]
    for r in x.itertuples():
        op=[q for q in op if q[1]>r.entry or q[4]==r.entry]
        cx=getattr(r,'capx',1.0); cx=1.0 if cx!=cx else cx
        if sum(1 for q in op if q[3]==r.side)>=mx[r.side] or sum(q[2] for q in op)+r.amt>B*cx*1.0001 or any(q[0]==r.code for q in op): continue
        op.append((r.code,r.exit,r.amt,r.side,r.entry)); tk.append({'code':r.code,'side':r.side,'entry':r.entry,'exit':r.exit,'amt':r.amt,'net':r.amt*r.ret-r.amt*r.cost,'signal':r.signal,'ret':r.ret})
    t=pd.DataFrame(tk)
    if short is not None:
        s=short[short.signal>=start].copy(); s['net']=s.net*B/1e7; s['amt']=s.amt*B/1e7; t=pd.concat([t,s[['code','side','entry','exit','amt','net','signal','ret']]])
    us=np.zeros(len(DAYS)); DV=DAYS.values
    for q in t[t.side!='空売り'].itertuples():
        i=np.searchsorted(DV,np.datetime64(q.entry)); j=np.searchsorted(DV,np.datetime64(q.exit)); us[i:max(j,i+1)]+=q.amt
    it=-np.maximum(us-C,0)*rate/250
    L=pd.concat([t[['exit','net','signal','side']],pd.DataFrame({'exit':DAYS.strftime('%Y-%m-%d'),'net':it,'signal':DAYS.strftime('%Y-%m-%d'),'side':'金利'})])
    eq=L.groupby('exit').net.sum().sort_index().cumsum(); y=L.groupby(L.exit.str[:4]).net.sum()
    P3=lambda a,b:round(L[(L.exit>=a)&(L.exit<b)].net.sum()/1e4)
    r=dict(計=round(L.net.sum()/1e4),年平均=round(L.net.sum()/1e4/18.55),落込=round((eq-eq.cummax()).min()/1e4),
           期1_08_13=P3('2008','2014'),期2_14_19=P3('2014','2020'),期3_20_26=P3('2020','2027'),直近10年=P3('2017','2027'),
           負け年=int((y<0).sum()),最悪年=round(y.min()/1e4),回数=len(t),金利=round(it.sum()/1e4),**{k:round(t[t.side==k].net.sum()/1e4) for k in t.side.unique()})
    return r,t,y
UN={'新高値':0.04,'RB':0.09,'IPO':0.07,'GD':0.07,'IR':0.07,'KR':0.20}
PUSE=['新高値','IPO','IR','RB','GD','KR']
