"""まとめPDF（手法ごとのまとめ）の数字を v21 のルールで作る。出力 /home/claude/bt18/methods_v21.json"""
src=open('/home/claude/bt18/v21cmp.py').read().split("T20=run(")[0]
exec(src)
import json
S=S21
# 法人の候補も v21（IPO−15%）に
SCx['IPO']=patch(SCx['IPO'],NEWIPO)
YRS=list(range(2008,2027))
def bdays(a,b): return np.busday_count(np.array(a,dtype='datetime64[D]'),np.array(b,dtype='datetime64[D]'))
def side_stats(t,side):
    x=t[t.side==side].copy()
    if not len(x): return None
    y=x.groupby(x.exit.str[:4].astype(int)).net.sum().reindex(YRS,fill_value=0)
    P3=lambda a,b:round(x[(x.exit>=str(a))&(x.exit<str(b))].net.sum()/1e4)
    w=x[x.net>0]; l=x[x.net<=0]
    return dict(total=round(x.net.sum()/1e4),n=len(x),win=round(len(w)/len(x)*100),avgw=round(w.ret.mean()*100,1),avgl=round(l.ret.mean()*100,1),
                days=int(round(bdays(x.entry.str[:10].values,x.exit.str[:10].values).mean())),p=[P3(2008,2014),P3(2014,2020),P3(2020,2027)],
                lose=int((y<0).sum()),years=[round(v/1e4) for v in y.values])
out={}
# ---- 個人（1,000万円・信用1.3倍・単利）
C0=1e7; kw=dict(lev=1.3,cap_per=1e7,liq=0.02,short=sh,side_cap={'RB':0.30,'GD':0.40})
r,t,yy=sim3(S,C0,useP,unP,**kw); us=usof(t); hp=hedge(us,C0)
t2=t.copy(); t2['exit']=pd.to_datetime(t2.exit); d=t2.groupby('exit').net.sum().reindex(DAYS,fill_value=0)
x=d+hp-np.maximum(us-C0,0)*0.028/250; eq=x.cumsum(); y=x.groupby(x.index.year).sum()
m=mtm(t,C0)+hp; e2=m.cumsum()
out['p']=dict(total=round(x.sum()/1e4),dd=round((eq-eq.cummax()).min()/1e4),ddm=round((e2-e2.cummax()).min()/1e4),lose=int((y<0).sum()),
             years=[round(v/1e4) for v in y.reindex(YRS,fill_value=0).values],h2516=[round(v/1e4) for v in hp.groupby(hp.index.year).sum().reindex(YRS,fill_value=0).values],
             sides={s:side_stats(t,s) for s in t.side.unique()})
# 個人の複利（ai2.ev と同じ）
E=C0; carry=0; rows=[]
for y_ in YRS:
    _,tt,yy2=sim3(S,E,useP,unP,**kw)
    us2=usof(tt); hp2=hedge(us2,E)
    gg=yy2.get(str(y_),0)+hp2[DAYS.year==y_].sum(); base=gg+carry; tx=max(base,0)*0.20315; carry=min(base,0)
    rows.append([y_,round(E/1e4),round(gg/1e4),round(tx/1e4),round((gg-tx)/1e4),round((E+gg-tx)/1e4)]); E+=gg-tx
out['p_comp']=rows
# ---- 法人（5,000万円・現物・単利）
def corp_hp(t,E):
    us=usof(t); amt=np.minimum(min(0.2*E,2e7),np.maximum(E-us,0)).shift(1).fillna(0)
    pos=pd.Series(0.0,index=DAYS).where(~ON,amt)*OK
    return pos*r16-pos.diff().abs().fillna(0)*0.001
E=5e7; _,tc,yc=sim2(SCx,E,useC,unC,lev=1.0,liq=0.05,side_cap={'RB':0.40})
hc=corp_hp(tc,E); dc=tc.assign(exit=pd.to_datetime(tc.exit)).groupby('exit').net.sum().reindex(DAYS,fill_value=0)+hc
uc=usof(tc); dc=dc-np.maximum(uc-E,0)*0.028/250; ec=dc.cumsum(); ycy=dc.groupby(dc.index.year).sum()
out['c']=dict(total=round(dc.sum()/1e4),dd=round((ec-ec.cummax()).min()/1e4),lose=int((ycy<0).sum()),
             h2516=[round(v/1e4) for v in hc.groupby(hc.index.year).sum().reindex(YRS,fill_value=0).values],
             sides={s:side_stats(tc,s) for s in tc.side.unique()})
E=5e7; carry=0; rows=[]
for y_ in YRS:
    _,t_,yy_=sim2(SCx,E,useC,unC,lev=1.0,liq=0.05,side_cap={'RB':0.40})
    h_=corp_hp(t_,E); gg=yy_.get(str(y_),0)+h_[DAYS.year==y_].sum(); base=gg+carry; tx=ctax(base); carry=min(base,0)
    rows.append([y_,round(E/1e4),round(gg/1e4),round(tx/1e4),round((gg-tx)/1e4),round((E+gg-tx)/1e4)]); E+=gg-tx
out['c_comp']=rows
# ---- 自動売買（300万円・現物・空売りなし・2516なし）の目安
_,ta,ya=sim3(S,3e6,useP,unP,lev=1.0,cap_per=1e7,liq=0.02,short=None,side_cap={'RB':0.30,'GD':0.40})
out['auto']=round(ta.net.sum()/1e4)
json.dump(out,open('/home/claude/kabu-75ma-daily/tools/methods_v21.json','w'),ensure_ascii=False,indent=1,default=int)
print(json.dumps({k:(v if k not in('p','c') else {kk:vv for kk,vv in v.items() if kk!='sides'}) for k,v in out.items()},ensure_ascii=False,default=int)[:3000])
for k in ('p','c'):
    for s,v in out[k]['sides'].items(): print(k,s,{a:b for a,b in v.items() if a!='years'})
