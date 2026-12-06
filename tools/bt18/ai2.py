exec(open('/home/claude/bt18/rb2516.py').read().split("R={}")[0])
import inspect,sys
src=open('/home/claude/bt18/pool2.py').read().split('def sim2(')[1].split('\ndef ')[0]; src='def sim2('+src; src=src.replace('def sim2(','def sim3(').replace("start='2008-05-01'):","start='2008-05-01',gcap=None,cush=None):")
src=src.replace("        amt=r.amt*m\n","""        if cush:
            yr=r.entry[:4]; yp=sum(v for e,v in real if e[:4]==yr and e<=r.entry)+sum(v for e,v in closed if str(e)[:4]==yr and str(e)<=r.entry)
            if yp<C*cush[0]: m*=cush[1]
        amt=r.amt*m
        if gcap and r.side in ('新高値','IPO','IR') and sum(q[2] for q in op if q[3] in ('新高値','IPO','IR'))+amt>B*gcap*1.0001: continue
""")
exec(src)
P2=PX['2516']; c16=P2.Close; m25=c16.rolling(25).mean()
above=(c16>m25).astype(float).reindex(DAYS).ffill().shift(1).fillna(0).astype(bool)
pos16=((P2.Close-P2.Low)/(P2.High-P2.Low)).reindex(DAYS)
IX=pd.read_pickle('IX.pkl'); g=IX['0070'].dropna(); dev=(g/g.rolling(25).mean()-1).reindex(DAYS).ffill()
def mkON(confirm):
    sig=(dev<=-0.15).fillna(False).values; on=np.zeros(len(DAYS),bool); i=0; n=len(DAYS)
    while i<n:
        if sig[i]:
            j=i
            if confirm:
                while j<n-1 and (pos16.iloc[j]<0.4 if pos16.iloc[j]==pos16.iloc[j] else False) and j-i<10: j+=1
            on[j+1:j+21]=True; i=j+1
        else: i+=1
    return pd.Series(on,index=DAYS)
ON0=ON; ONc=mkON(True)
def hedge(us,E,hr_up=0.5,on=None,cash=0.0):
    on=ON0 if on is None else on
    ratio=pd.Series(0.5,index=DAYS).where(~above,hr_up)
    pos=-(ratio*us).shift(1).fillna(0); pos=pos.where(~on,min(0.2*E,2e7))*OK
    hp=pos*r16-(-pos.clip(upper=0))*0.0115/250-pos.diff().abs().fillna(0)*0.001
    if cash: hp=hp+np.maximum(E-us-pos.clip(lower=0),0)*cash/250
    return hp
def ev(nm,use=None,gcap=None,cush=None,hr_up=0.5,on=None,liq=0.02,cash=0.0,comp=True):
    use=use or useP; C0=1e7
    kw=dict(lev=1.3,cap_per=1e7,liq=liq,short=sh,side_cap={'RB':0.30,'GD':0.40},gcap=gcap,cush=cush)
    r,t,yy=sim3(S,C0,use,unP,**kw); us=usof(t); hp=hedge(us,C0,hr_up,on)
    t2=t.copy(); t2['exit']=pd.to_datetime(t2.exit); d=t2.groupby('exit').net.sum().reindex(DAYS,fill_value=0)
    x=d+hp-np.maximum(us-C0,0)*0.028/250; eq=x.cumsum(); y=x.groupby(x.index.year).sum()
    m=mtm(t,C0)+hp; e2=m.cumsum()
    Pp=lambda a,b:round(x[(x.index>=a)&(x.index<b)].sum()/1e4)
    out=f'{nm:28s} 単利{x.sum()/1e4:6.0f} 落込{(eq-eq.cummax()).min()/1e4:5.0f} 含み{(e2-e2.cummax()).min()/1e4:5.0f} 負{int((y<0).sum())} 期{Pp("2008","2014")}/{Pp("2014","2020")}/{Pp("2020","2027")} 10年{y[2010]/1e4:+.0f} 12年{y[2012]/1e4:+.0f}'
    if comp:
        E=C0; carry=0; rows=[]
        for y_ in range(2008,2027):
            _,tt,yy2=sim3(S,E,use,unP,**kw)
            ty=tt[pd.to_datetime(tt.exit).dt.year==y_]; dd_=mtm(ty,E); us2=usof(tt); hp2=hedge(us2,E,hr_up,on,cash)
            xx=(dd_+hp2)[DAYS.year==y_]; ee=xx.cumsum(); ddv=(ee-ee.cummax()).min()
            gg=yy2.get(str(y_),0)+hp2[DAYS.year==y_].sum(); base=gg+carry; tx=max(base,0)*0.20315; carry=min(base,0)
            rows.append((y_,E,gg,ddv)); E+=gg-tx
        D=pd.DataFrame(rows,columns=['y','E','g','dd']); p=D.dd/D.E*100
        out+=f' | 複利{E/1e8:5.2f}億 負{(D.g<0).sum()} 含み%最悪{p.min():.0f} 08-14最悪{p[D.y<=2014].min():.0f} 平均{p.mean():.1f}'
    print(out,flush=True)
if __name__=='__main__':
    grp=sys.argv[1]
    if grp=='a':
        ev('今')
        ev('③月末月初なし',use=[k for k in useP if k!='TM'])
        for gc in (0.5,0.6,0.7,0.8): ev(f'①順張り合算{int(gc*100)}%',gcap=gc)
    if grp=='b':
        for th,k in ((0.05,0.7),(0.05,0.6),(0.05,0.8),(0.10,0.7),(0.15,0.7),(0.0,0.7)): ev(f'②年初来{int(th*100)}%未満→{k}倍',cush=(th,k))
    if grp=='c':
        for hu in (0.2,0.25,0.35): ev(f'⑦25日線上は保険{int(hu*100)}%',hr_up=hu)
        ev('⑦下げ切り 陽線確認',on=ONc)
        ev('⑦両方(20%+確認)',hr_up=0.2,on=ONc)
        for lq in (0.015,0.03): ev(f'⑧売買代金{lq*100:.1f}%',liq=lq)
        ev('⑧余り資金 年1%',cash=0.01)
