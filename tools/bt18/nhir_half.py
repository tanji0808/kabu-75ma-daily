"""新高値・IRの条件が、条件を決めたときに使っていない年でも効くか（2008〜2016年は当時のデータに無かった＝本当の確認期間）。"""
exec(open('/home/claude/bt18/nh_ir.py').read())
N=pd.read_pickle('/home/claude/bt18/nh_full.pkl')
col='f1_a20_t20'; N['r']=N[f'{col}_ret']; pass
N=N[N.r.notna()]
def per(s):
    y=s.str[:4].astype(int); return np.select([y<=2016,y<=2021],['A 08-16(未使用)','B 17-21(条件を選んだ)'],'C 22-26(その後)')
def show(nm,x,rcol='r'):
    x=x.assign(p=per(x.signal))
    # 月ごとにまとめた平均のt値（同じ月の取引は似た動きをするので）
    out=[]
    for p,g in x.groupby('p'):
        m=g.groupby(g.signal.str[:7])[rcol].mean(); t=m.mean()/(m.std(ddof=1)/np.sqrt(len(m))) if len(m)>2 else np.nan
        out.append(f'{p}: {len(g):5d}回 平均{g[rcol].mean()*100:+5.2f}% 勝率{(g[rcol]>0).mean()*100:3.0f}% t={t:4.1f}')
    print(f'{nm:26s} | '+' | '.join(out))
base=(N.rev!=-1)&(~N.alert)
mkt=(N.nb30<=430)&N.spx_up
show('新高値 全部（条件なし）',N)
show('新高値 市場条件だけ',N[mkt])
show('新高値 点数60未満(市場OK)',N[mkt&base&(N.sc<60)])
show('新高値 本番（点数60以上ほか）',N[mkt&base&(N.sc>=60)&(N.rs_pct>=50)&(N.ss<4)])
for lo,hi in ((60,70),(70,80),(80,200)):
    show(f'  点数{lo}〜{hi}',N[mkt&base&(N.sc>=lo)&(N.sc<hi)&(N.rs_pct>=50)&(N.ss<4)])
show('新高値 点数60以上・市場条件なし',N[base&(N.sc>=60)&(N.rs_pct>=50)&(N.ss<4)])
# IR
E=pd.read_csv('backtest/ir_events.csv.gz',dtype={'code':str}); E=E[E.rdate>='2008-05-01']
gn=E.apply(lambda r: bool(ir_rules.good_news(r)),axis=1)
E['r']=E.n60
show('IR 良い知らせ（全部・60日持ち）',E[gn].rename(columns={'rdate':'signal'}))
show('IR 良い知らせ＋反応+5%ほか',E[gn&(E.day>=0.05)&(E.clv>=0.7)&(E.pre20<=0.30)&(E.tv20>=3e7)].rename(columns={'rdate':'signal'}))
I=pd.read_pickle('/home/claude/bt18/ir.pkl')
show('IR 本番（全条件・−10%損切り）',I,'ret')
show('IR 反応が良くない知らせ（参考）',E[~gn&(E.day>=0.05)&(E.clv>=0.7)].rename(columns={'rdate':'signal'}))
