import pickle,pandas as pd,numpy as np,sys
B=pickle.load(open('base_series.pkl','rb')); x,m,t,us=B['x'],B['m'],B['t'],B['us']; DAYS=x.index
PX=pickle.load(open('/home/claude/jqp/prices.pkl','rb'))
TPX=pd.read_csv('/home/claude/k18/data/jq/topix.csv.gz',index_col='Date',parse_dates=True).C
D=TPX.index[TPX.index>='2007-06-01']
codes=[k for k,v in PX.items() if k[:4].isdigit() and len(v)>130]
C=pd.DataFrame({k:PX[k].Close for k in codes}).reindex(D)
TV=pd.DataFrame({k:PX[k].Close*PX[k].Volume for k in codes}).reindex(D).rolling(20).mean()
R=C.pct_change(fill_method=None)
H=pd.read_csv('/home/claude/k18/data/jq/master_history.csv.gz',dtype=str,usecols=['Date','Code','S33','Mrgn']); H['code']=H.Code.str[:4]; H['Date']=pd.to_datetime(H.Date)
L=t[t.side!='空売り'].copy(); L['e']=pd.to_datetime(L.entry); L['x']=pd.to_datetime(L.exit)
wk=pd.Series(DAYS.isocalendar().week.values,index=DAYS); last=DAYS[wk.ne(wk.shift(-1)).values]
def basket():
    ret=pd.Series(0.0,index=DAYS); turn=pd.Series(0.0,index=DAYS); prev=set(); corrs=[]
    for k,d in enumerate(last[:-1]):
        hold=L[(L.e<=d)&(L.x>d)]
        if hold.empty: prev=set(); continue
        w=hold.groupby('code').amt.sum(); w=w[[c for c in w.index if c in R.columns]]
        if w.empty: continue
        i=D.get_loc(d); win=R.iloc[i-119:i+1]
        rp=(win[w.index].fillna(0)*w.values).sum(axis=1)/w.sum()
        snap=H[H.Date<=d]; s=snap[snap.Date==snap.Date.max()]
        cand=[c for c in s[(s.Mrgn=='2')&(s.S33!='9999')].code.unique() if c in R.columns and c not in w.index and TV[c].iloc[i]>=3e8 and win[c].notna().sum()>=100]
        cr=win[cand].corrwith(rp).dropna(); sel=cr.nlargest(30).index.tolist(); corrs.append(cr[sel].mean())
        nxt=last[k+1]; per=DAYS[(DAYS>d)&(DAYS<=nxt)]
        ret[per]=R.loc[per,sel].fillna(0).mean(axis=1).values
        ch=len(set(sel)^prev)/max(len(sel),1); turn[per[0]]=ch; prev=set(sel)
    return ret,turn,np.mean(corrs)
ret,turn,mc=basket(); pickle.dump((ret,turn),open('synth_ret.pkl','wb'))
print('選んだ30銘柄と保有株の相関（平均）',round(mc,2))
lv=us.shift(1).fillna(0)
def hedge(rr,ratio,start=None,borrow=0.02,tc=0.001,turnv=None):
    pos=-(ratio*lv)
    if start: pos=pos.where(DAYS>=start,0)
    h=pos*rr-(-pos)*borrow/250-pos.diff().abs().fillna(0)*tc
    if turnv is not None: h=h-(-pos)*turnv*tc*2
    return h
def rep(nm,h):
    xx=x+h; mm=m+h; eq=mm.cumsum(); dd=eq-eq.cummax(); y=xx.groupby(xx.index.year).sum()
    Pp=lambda a,b:round(xx[(xx.index>=a)&(xx.index<b)].sum()/1e4)
    yd=mm.groupby(mm.index.year).apply(lambda s:(s.cumsum()-s.cumsum().cummax()).min())
    def seg(a,b):
        e=mm[a:b].cumsum(); return (e-e.cummax()).min()/1e4
    print(f'{nm:30s} 単利{xx.sum()/1e4:6.0f} 維持率{xx.sum()/x.sum()*100:5.1f}% 含み込み最大{dd.min()/1e4:5.0f} 負{int((y<0).sum())} 期{Pp("2008","2014")}/{Pp("2014","2020")}/{Pp("2020","2027")} ヘッジ損益{h.sum()/1e4:+5.0f} 落込み 08-09:{seg("2008-09-24","2009-03-12"):4.0f} 10-11:{seg("2010-04-26","2011-03-15"):4.0f} 14秋:{seg("2014-08-25","2014-12-17"):4.0f} 14春:{seg("2014-01-20","2014-02-14"):4.0f}',flush=True)
rep('ヘッジなし',pd.Series(0.0,index=DAYS))
for r_ in (0.2,0.3,0.4,0.5): rep(f'B 保有株連動の30銘柄売り {int(r_*100)}%',hedge(ret,r_,turnv=turn))
for code,st in (('1563','2011-11-29'),('1551','2013-07-16')):
    rr=PX[code].Close.pct_change().reindex(DAYS).fillna(0)
    for r_ in (0.2,0.3,0.4): rep(f'C {code} 売り {int(r_*100)}%（{st[:7]}〜）',hedge(rr,r_,start=st))
