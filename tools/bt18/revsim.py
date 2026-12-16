"""2026-12-16：上方修正・増配・下方修正の検証を ai3.py の基準（v21・sim4・2516の保険・税引き複利）で比べる。
1: IRの上方修正のしきい値 +15%→+5%   2: +10%   3: 新高値で、直近60日に下方修正（−5%以下）・減配があった銘柄を外す   4: 1と3の両方"""
import sys, pickle
MODE=sys.argv[1]; sys.argv=['x','0']
exec(open('/home/claude/bt18/ai3.py').read().split("grp=sys.argv[1]")[0])
_ns={}; exec(open('/home/claude/bt18/methods.py').read(),_ns)
def _patch(base,new):
    k=['code','signal']; return base.drop(columns=['ret','exit']).merge(new[k+['ret','exit']],on=k,how='left')
S['IPO']=_patch(S['IPO'],_ns['ipo'](stop=0.15,tp=0.30)); S['GD']=_patch(S['GD'],_ns['gd'](tp=None,stop=0.15)[0])
def ir_swap(fn):
    new=pd.read_pickle(fn); old=S['IR']
    extra=[c for c in old.columns if c not in new.columns]
    if extra:   # 今のIRの表にある列（pbr など）を、同じ銘柄・同じ日の行から引き継ぐ（無いものは空）
        new=new.merge(old[['code','signal']+extra],on=['code','signal'],how='left')
    S['IR']=new[old.columns]
def nh_excl():
    d=pd.read_csv('/home/claude/k18/backtest/ir_events.csv.gz',dtype={'code':str})
    bad=d[((d.kind=='業績修正')&(d.rev<=-0.05))|((d.kind=='配当修正')&(d.drev<0))][['code','date']]
    bad=bad.assign(ed=pd.to_datetime(bad.date)).sort_values('ed')[['code','ed']]
    t=S['新高値'].copy(); t['_i']=range(len(t)); t['sd']=pd.to_datetime(t.signal); t['code']=t.code.astype(str)
    m=pd.merge_asof(t.sort_values('sd'),bad,left_on='sd',right_on='ed',by='code',direction='backward',tolerance=pd.Timedelta(days=60))
    drop=set(m.loc[m.ed.notna(),'_i']); print('新高値から外す',len(drop))
    S['新高値']=S['新高値'][[i not in drop for i in range(len(S['新高値']))]]
if MODE=='0': ev('今（v21）')
if MODE=='1': ir_swap('/home/claude/bt18/ir_rev05.pkl'); ev('IR 上方修正+5%以上')
if MODE=='2': ir_swap('/home/claude/bt18/ir_rev10.pkl'); ev('IR 上方修正+10%以上')
if MODE=='3': nh_excl(); ev('新高値 下方修正・減配の銘柄を外す')
if MODE=='4': ir_swap('/home/claude/bt18/ir_rev05.pkl'); nh_excl(); ev('IR+5%・新高値で下方修正を外す')
if MODE=='5': ir_swap('/home/claude/bt18/ir_rev15.pkl'); ev('確認：IRを作り直した+15%（今と同じはず）')
