exec(open("/home/claude/bt18/comp_mtm.py").read().split("\nYRS=")[0])
IX=pd.read_pickle('IX.pkl'); g=IX['0070'].dropna()
dev25=(g/g.rolling(25).mean()-1).reindex(DAYS).ffill().shift(1)
sig=(dev25<=-0.15).fillna(False).values; on=np.zeros(len(DAYS),bool)
for i in np.where(sig)[0]: on[i:i+20]=True
ON=pd.Series(on,index=DAYS)
r16=PX['2516'].Close.pct_change().reindex(DAYS).fillna(0); OK=pd.Series(DAYS>='2018-02-02',index=DAYS)
SCx=dict(SC); SCx['RB']=SC['RB'].assign(mult=np.where((SC['RB'].n200<0)&(SC['RB'].t20x>-0.03),0.0,1.0))
S,sh=CF['休む']
def ctax(g): return 0 if g<=0 else min(g,8e6)*0.25+max(g-8e6,0)*0.34
def usof(t):
    us=pd.Series(0.0,index=DAYS); DV=DAYS.values
    for q in t[t.side!='空売り'].itertuples():
        i=np.searchsorted(DV,np.datetime64(q.entry)); j=np.searchsorted(DV,np.datetime64(q.exit)); us.iloc[i:max(j,i+1)]+=q.amt
    return us
def run(nm,who,short,buy):
    E=1.5e7 if who=='個人' else 5e7; carry=0; rows=[]
    for y_ in range(2008,2027):
        if who=='個人': _,t,yy=sim2(S,E,useP,unP,lev=1.3,cap_per=3e6,short=sh,side_cap={'RB':0.30,'GD':0.40})
        else: _,t,yy=sim2(SCx,E,useC,unC,lev=1.0,liq=0.05,side_cap={'RB':0.40})
        ty=t[pd.to_datetime(t.exit).dt.year==y_]; d=mtm(ty,E); us=usof(t)
        pos=pd.Series(0.0,index=DAYS)
        if short: pos=-(0.5*us).shift(1).fillna(0)
        if buy:
            amt=min(0.2*E,2e7) if who=='個人' else np.minimum(min(0.2*E,2e7),np.maximum(E-us,0)).shift(1).fillna(0)
            pos=pos.where(~ON, amt)
        pos=pos*OK
        hp=pos*r16 - (-pos.clip(upper=0))*0.0115/250 - pos.diff().abs().fillna(0)*0.001
        x=(d+hp)[DAYS.year==y_]; e=x.cumsum(); dd=(e-e.cummax()).min()
        hy=hp[DAYS.year==y_].sum(); gg=yy.get(str(y_),0)+hy; base=gg+carry
        tx=(max(base,0)*0.20315) if who=='個人' else ctax(base); carry=min(base,0)
        rows.append(dict(年=y_,元手=E,本体=gg-hy,ETF=hy,利益=gg,税=tx,含み損=dd,取引=len(ty),勝率=(ty.net>0).mean())); E+=gg-tx
    D=pd.DataFrame(rows); p=D.含み損/D.元手*100
    print(f'{nm:26s} 最後{E/1e8:5.2f}億 負け年{(D.利益<0).sum()} 2516計{D.ETF.sum()/1e4:+,.0f}万 含み損最悪{p.min():.0f}% 2018以降最悪{p[D.年>=2018].min():.0f}%',flush=True)
    return D
R={}
R['個人_売り']=run('個人 2516売りだけ','個人',True,False)
R['個人_売り+買い']=run('個人 2516売り＋下げ切りで買い','個人',True,True)
R['法人_今']=run('法人 今のまま','法人',False,False)
R['法人_買いだけ']=run('法人 下げ切りで2516買いだけ','法人',False,True)
R['法人_売り+買い']=run('法人 2516売り＋買い（信用口座後）','法人',True,True)
pickle.dump(R,open('rb2516.pkl','wb'))
