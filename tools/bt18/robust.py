exec(open('/home/claude/bt18/final3.py').read().split("r,t,y=sim2(SPx")[0])
def daily(t,C):
    us=np.zeros(len(DAYS)); DV=DAYS.values
    for q in t[t.side!='空売り'].itertuples():
        i=np.searchsorted(DV,np.datetime64(q.entry)); j=np.searchsorted(DV,np.datetime64(q.exit)); us[i:max(j,i+1)]+=q.amt
    it=pd.Series(-np.maximum(us-C,0)*0.028/250,index=DAYS)
    d=t.groupby('exit').net.sum(); d.index=pd.to_datetime(d.index); d=d.reindex(DAYS,fill_value=0)+it; return d
def stats(d):
    eq=d.cumsum(); y=d.groupby(d.index.year).sum(); r12=d.rolling(250).sum()
    return dict(計=round(d.sum()/1e4),落込=round((eq-eq.cummax()).min()/1e4),負け年=int((y<0).sum()),最悪年=round(y.min()/1e4),最悪の1年間=round(r12.min()/1e4))
OUT={}
for lab,S,C,use,un,kw in (('個人',SPx,1.5e7,useP,unP,dict(lev=1.3,cap_per=3e6,short=SH0,side_cap=capP)),('法人',SCx,5e7,useC,unC,dict(liq=0.05,side_cap=capC))):
    print('=====',lab)
    print('-- 1. 始める年をずらす')
    for st in range(2008,2021,2):
        r,t,y=sim2(S,C,use,un,start=f'{st}-01-01',**kw); d=daily(t,C); d=d[d.index>=f'{st}-01-01']
        print(st,'年から',stats(d),flush=True)
    r,t,y=sim2(S,C,use,un,**kw); d0=daily(t,C); print('-- 3. 18年半全体',stats(d0))
    r12=d0.rolling(250).sum(); print('   1年間の利益がマイナスだった期間の割合',round((r12<0).mean()*100),'%','／ 最悪の1年間が終わった日',r12.idxmin().date())
    print('-- 4. 取引の2割をランダムに抜く×200回')
    rng=np.random.default_rng(0); res=[]
    for k in range(200):
        tt=t[rng.random(len(t))>0.2]; dd=daily(tt,C); s=stats(dd); res.append((s['計'],s['落込'],s['負け年']))
    R=pd.DataFrame(res,columns=['計','落込','負け年'])
    print('   利益 中央値',int(R.計.median()),'下位5%',int(R.計.quantile(0.05)),'／ 落ち込み 中央値',int(R.落込.median()),'悪い方5%',int(R.落込.quantile(0.05)),'最悪',int(R.落込.min()),'／ 負けた年 中央値',R.負け年.median(),'最大',R.負け年.max())
    OUT[lab]=R
