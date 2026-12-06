import sys
src=open('/home/claude/bt18/lock.py').read().split("V={")[0]
src=src.replace("exec(open('/home/claude/bt18/ai3.py').read().split(\"grp=sys.argv[1]\")[0])","exec(open('/home/claude/bt18/ai3.py').read().split(\"grp=sys.argv[1]\")[0].replace('08-14最悪{p[D.y<=2014].min():.0f}','08-14最悪{p[D.y<=2014].min():.0f} 18以降最悪{p[D.y>=2018].min():.0f} 18以降平均{p[D.y>=2018].mean():.1f}'))")
exec(src)
HB=pd.read_pickle('basket_hb.pkl').reindex(DAYS).fillna(0)
mf=pd.Series(DAYS.month,index=DAYS); mf=mf.ne(mf.shift())
def mk2(on_th,off_th,k,pre):
    def h(us,E,hr_up=0.5,on=None,cash=0.0):
        hp=base_hedge(us,E,hr_up,on,cash)
        G=ugain(LAST['t'])/E; st=np.zeros(len(DAYS),bool); a=False; onv=ON0.values; gv=G.shift(1).fillna(0).values
        for i in range(len(DAYS)):
            if onv[i]: a=False
            elif not a and gv[i]>=on_th: a=True
            elif a and gv[i]<off_th: a=False
            st[i]=a
        add=-(k*E*G.shift(1).clip(lower=0)).where(pd.Series(st,index=DAYS),0)
        a16=add*OK; hp=hp+a16*r16-(-a16)*0.0115/250-a16.diff().abs().fillna(0)*0.001
        if pre:
            aB=add*(~OK); hp=hp+aB*HB-(-aB)*0.02/250-(-aB)*0.004*mf-aB.diff().abs().fillna(0)*0.001
        return hp
    return h
g=sys.argv[1]
if g=='a':
    hedge=base_hedge; ev('今')
    hedge=mk2(0.15,0.10,1.0,False); ev('含み益ロック 2018〜 15%/100%')
if g=='b':
    hedge=mk2(0.15,0.10,0.5,True); ev('含み益ロック 全期間(〜2018はバスケット) 15%/50%')
    hedge=mk2(0.15,0.10,1.0,True); ev('含み益ロック 全期間(〜2018はバスケット) 15%/100%')
