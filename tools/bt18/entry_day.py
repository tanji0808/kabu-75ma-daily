"""新高値・IPO：合図の翌日（買う日）の値動きと、買い方を変えた場合の比較（同じ出口）。"""
exec(open('/home/claude/bt18/base.py').read())
N=pd.read_pickle('/home/claude/bt18/nh_full.pkl')
col='f1_a20_t20'
m=(N.sc>=60)&(N.rev!=-1)&(N.rs_pct>=50)&(N.ss<4)&(~N.alert)&N[f'{col}_ret'].notna()&(N.nb30<=430)&N.spx_up
NH=N[m][['code','signal']].copy()
I=pd.read_pickle('/home/claude/k18/ipo.pkl')[['code','signal']].copy()
def ex_nh(o,h,l,c,e,px,first_open):
    line=px*(1-0.06); hc=0.0
    for j in range(e,min(len(c),e+120)):
        if (j>e or first_open is False and False) and o[j]<=line: return o[j]/px-1
        if j>e or first_open:
            if l[j]<=line: return line/px-1
        hc=max(hc,c[j])
        if hc>=px*1.20: line=max(line,px,hc*0.80)
    return c[min(len(c),e+120)-1]/px-1
def ex_ipo(o,h,l,c,e,px,first_open):
    sl,tg=px*0.85,px*1.30
    for j in range(e,min(len(c),e+120)):
        if j>e:
            if o[j]<=sl: return o[j]/px-1
            if o[j]>=tg: return o[j]/px-1
        if j>e or first_open:
            if l[j]<=sl: return -0.15
            if h[j]>=tg: return 0.30
    return c[min(len(c),e+120)-1]/px-1
def study(nm,D,ex):
    R=[]
    for x in D.itertuples():
        if x.code not in P: continue
        a=arr(x.code); t=a['i'].get(x.signal)
        if t is None or t+2>=len(a['c']): continue
        o,h,l,c=a['o'],a['h'],a['l'],a['c']; e=t+1
        r=dict(y=x.signal[:4],gap=o[e]/c[t]-1,day1=c[e]/o[e]-1,low1=l[e]/o[e]-1,nxt=o[e+1]/o[e]-1)
        r['A寄り']=ex(o,h,l,c,e,o[e],True)
        r['B引け']=ex(o,h,l,c,e+1,c[e],False) if e+1<len(c) else np.nan   # 買った日の引けで買い、翌日から判定
        r['D翌々日寄り']=ex(o,h,l,c,e+1,o[e+1],True)
        for k in (0.01,0.02,0.03):
            lim=c[t]*(1-k); fill=min(o[e],lim) if l[e]<=lim else None
            r[f'C指値-{int(k*100)}%']=ex(o,h,l,c,e+1,fill,False)+(c[e]/fill-1) if fill else np.nan
        R.append(r)
    R=pd.DataFrame(R); R['h']=np.where(R.y<'2018','前半08-17','後半18-26')
    print(f'===== {nm}  {len(R)}回')
    for h_,g in list(R.groupby('h'))+[('全体',R)]:
        print(f' {h_}: 窓 平均{g.gap.mean()*100:+.2f}%（下で始まる{(g.gap<0).mean()*100:.0f}%）｜買った日 寄り→引け 平均{g.day1.mean()*100:+.2f}% 下げ{(g.day1<0).mean()*100:.0f}%（中央値{g.day1.median()*100:+.2f}%）｜日中の安値 平均{g.low1.mean()*100:+.2f}%｜翌日の寄りまで{g.nxt.mean()*100:+.2f}%')
        s=' '.join(f'{k}:{g[k].mean()*100:+.2f}%×{g[k].notna().mean()*100:.0f}%={g[k].fillna(0).mean()*100:+.2f}' for k in ('A寄り','B引け','D翌々日寄り','C指値-1%','C指値-2%','C指値-3%'))
        print('    1回の平均×買えた割合＝合図1回あたり →',s)
study('新高値',NH,ex_nh); study('IPO',I,ex_ipo)
