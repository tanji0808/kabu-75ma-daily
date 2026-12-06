exec(open('/home/claude/bt18/ai2.py').read().split("if __name__")[0])
r13=PX['1306'].Close.pct_change().reindex(DAYS).fillna(0)
def window(k):
    w=pd.Series(False,index=DAYS); st=pd.Series(False,index=DAYS)
    for q in S[k].itertuples():
        a=pd.Timestamp(q.entry); b=pd.Timestamp(q.exit)
        # 引けで買う→翌日から引けで売る日まで値動きを受ける
        m=(DAYS>a)&(DAYS<=b); w|=m
        if m.any(): st[DAYS[m][0]]=True
    return w,st
W1,S1=window('KR'); W2,S2=window('TM'); WIN=W1|W2; START=S1|S2
def run(C0,personal=True,tax='p',over=True):
    E=C0; carry=0; rows=[]
    for y_ in range(2008,2027):
        if personal:
            _,t,yy=sim3(S,E,useP,unP,lev=1.3,cap_per=1e7,liq=0.02,short=sh,side_cap={'RB':0.30,'GD':0.40}); us=usof(t); hp=hedge(us,E)
        idle=np.maximum(E-us-(-0 if True else 0),0).shift(1).fillna(0)   # 自分のお金で、株に使っていない分
        ov=(idle*r13-idle*0.002*START.astype(float))*WIN if over else 0*r13
        ty=t[pd.to_datetime(t.exit).dt.year==y_]; xx=(mtm(ty,E)+hp+ov)[DAYS.year==y_]; ee=xx.cumsum(); dd=(ee-ee.cummax()).min()
        g=yy.get(str(y_),0)+hp[DAYS.year==y_].sum()+ov[DAYS.year==y_].sum()
        base=g+carry
        tx=(max(base,0)*0.20315) if tax=='p' else (0 if base<=0 else min(base,8e6)*0.25+max(base-8e6,0)*0.34)
        carry=min(base,0); rows.append((y_,E,g,ov[DAYS.year==y_].sum(),dd)); E+=g-tx
    return rows,E
import sys
for C0,tax,nm in ((1e7,'p','個人1,000万'),):
    for over in (False,True):
        rows,E=run(C0,True,tax,over)
        D=pd.DataFrame(rows,columns=['y','E','g','ov','dd']); p=D.dd/D.E*100
        print(nm,'上乗せ' if over else 'なし','複利',round(E/1e8,2),'億 上乗せ合計',round(D.ov.sum()/1e4),'万 年内含み損%最悪',round(p.min(),1),'平均',round(p.mean(),1),flush=True)
        if over: print(D.assign(E=(D.E/1e4).round(),ov=(D.ov/1e4).round(),pct=p.round(1))[['y','E','ov','pct']].to_string(index=False))
