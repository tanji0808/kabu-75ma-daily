exec(open('/home/claude/bt18/nh_ir.py').read())
per=lambda s:s.groupby(pd.cut(s.index.year,[2007,2013,2019,2026],labels=['08-13','14-19','20-26']),observed=False).agg(['size','mean','sum']).round(4)
# (b) 月末・月初：1306 を月末の4営業日前の引けで買い、翌月の3営業日目の引けで売る
a=arr('1306'); d=pd.Series(a['c'],index=pd.to_datetime(a['d']))
mon=d.groupby([d.index.year,d.index.month])
rows=[]
keys=list(mon.groups.keys())
for i in range(len(keys)-1):
    g=mon.get_group(keys[i]); g2=mon.get_group(keys[i+1])
    if len(g)<6 or len(g2)<4: continue
    for nb,na in ((4,3),(3,3),(5,4),(2,2)):
        rows.append(dict(t=g.index[-nb-1],nb=nb,na=na,ret=g2.iloc[na-1]/g.iloc[-nb-1]-1))
R=pd.DataFrame(rows).set_index('t')
for (nb,na),g in R.groupby(['nb','na']):
    print('月末月初',nb,na); print(per(g.ret).to_string())
# 比較：いつ持っても同じ日数持った時の平均
dd=d.pct_change(7).shift(-7).dropna(); print('7日持った平均',per(dd).to_string())
# (c) 3月・9月の権利落ちの後：権利落ち日の引けで買って N 営業日
for N in (5,10,20):
    rr=[]
    for y in range(2008,2027):
        for m in (3,9):
            md=[x for x in TDS if x[:7]==f'{y}-{m:02d}']
            if len(md)<5: continue
            off=3 if f'{y}-{m:02d}'<'2019-07' else 2
            ex=TDS[TDI[md[-off]]+1]
            if ex in a['i'] and a['i'][ex]+N<len(a['c']): rr.append((pd.Timestamp(ex),a['c'][a['i'][ex]+N]/a['c'][a['i'][ex]]-1))
    s=pd.Series(dict(rr)); print('権利落ち後',N,'日'); print(per(s).to_string())
