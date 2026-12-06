exec(open("/home/claude/bt18/comp_mtm.py").read().split("\nYRS=")[0])
IX=pd.read_pickle('IX.pkl')
rT=IX['0000'].pct_change(fill_method=None).reindex(DAYS); rG=IX['0070'].pct_change(fill_method=None).reindex(DAYS)
r16=PX['2516'].Close.pct_change().reindex(DAYS)
SCx=dict(SC); SCx['RB']=SC['RB'].assign(mult=np.where((SC['RB'].n200<0)&(SC['RB'].t20x>-0.03),0.0,1.0))
def ctax(g): return 0 if g<=0 else min(g,8e6)*0.25+max(g-8e6,0)*0.34
def usof(t):
    us=pd.Series(0.0,index=DAYS); DV=DAYS.values
    for q in t[t.side!='空売り'].itertuples():
        i=np.searchsorted(DV,np.datetime64(q.entry)); j=np.searchsorted(DV,np.datetime64(q.exit)); us.iloc[i:max(j,i+1)]+=q.amt
    return us
def run(nm,lev=1.0,hedge=None,start2516='2018-02-02'):
    E=5e7; carry=0; rows=[]
    for y_ in range(2008,2027):
        _,t,yy=sim2(SCx,E,useC,unC,lev=lev,liq=0.05,side_cap={'RB':0.40})
        ty=t[pd.to_datetime(t.exit).dt.year==y_]; d=mtm(ty,E); us=usof(t)
        hp=pd.Series(0.0,index=DAYS)
        if hedge=='topix_bear':   # 現金の余りでTOPIXベアETFを買う（持ち株の半分まで）
            h=np.minimum(0.5*us,np.maximum(E-us,0)).shift(1).fillna(0); hp=-(h*rT).fillna(0)-h*0.009/250
        if hedge=='2516':
            h=(0.5*us).shift(1).fillna(0); hp=(-(h*r16).fillna(0)-h*0.0115/250)*(DAYS>=start2516)
        if hedge=='g_proxy':
            h=(0.5*us).shift(1).fillna(0); hp=-(h*rG).fillna(0)-h*0.0115/250
        x=(d+hp)[DAYS.year==y_]; e=x.cumsum(); dd=(e-e.cummax()).min()
        g=yy.get(str(y_),0)+hp[DAYS.year==y_].sum(); base=g+carry; tx=ctax(base); carry=min(base,0)
        rows.append(dict(年=y_,元手=E,利益=g,税=tx,含み損=dd,取引=len(ty),勝率=(ty.net>0).mean())); E+=g-tx
    D=pd.DataFrame(rows); p=D.含み損/D.元手*100
    print(f'{nm:24s} 最後{E/1e8:5.2f}億 平均利益{(D.利益/D.元手).mean()*100:4.0f}% 負け年{(D.利益<0).sum()} 含み損 最悪{p.min():4.0f}% 15%超{(p<-15).sum()}年 10%超{(p<-10).sum()}年 2018以降最悪{p[D.年>=2018].min():4.0f}%', [round(v) for v in p],flush=True)
    return D
R={}
R['今']=run('今（現物・資金100%）')
for lv in (0.8,0.6): R[f'{lv}']=run(f'資金の{lv:.0%}だけ使う',lev=lv)
R['bear']=run('TOPIXベアETFを買う',hedge='topix_bear')
R['2516']=run('2516信用売り(2018〜)',hedge='2516')
pickle.dump(R,open('corp_dd.pkl','wb'))
