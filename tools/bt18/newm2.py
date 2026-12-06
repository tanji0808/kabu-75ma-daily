exec(open('/home/claude/bt18/nh_ir.py').read())
E=pd.read_csv('backtest/ir_events.csv.gz',dtype={'code':str})
print(E.kind.value_counts().to_string())
E['good']=[bool(ir_rules.good_news(r)) for r in E.to_dict('records')]
E['P']=pd.cut(E.rdate.str[:4].astype(int),[2007,2013,2019,2026],labels=['08-13','14-19','20-26'])
base=(E.day>=0.05)&(E.clv>=0.7)&(E.pre20<=0.30)&(E.tv20>=3e7)
x=E[base]
x=x.assign(r=x.s8h60)  # 参考：−8%損切り60日
print('今の良いニュース', x[x.good].groupby('P',observed=False).r.agg(['size','mean']).round(3).to_string())
for nm,m in (('進捗+15%以上',(x.prog>=0.15)&~x.good),('進捗+25%以上',(x.prog>=0.25)&~x.good),('前年比+30%以上',(x.yoy>=0.3)&~x.good),('前年比+50%以上',(x.yoy>=0.5)&~x.good),
             ('配当予想+20%以上',(x.drev>=0.2)&~x.good),('進捗+15%・前年比+20%',(x.prog>=0.15)&(x.yoy>=0.2)&~x.good),('それ以外の+5%反応',~x.good)):
    print(nm, x[m].groupby('P',observed=False).r.agg(['size','mean']).round(3).to_string().replace('\n',' | '))
