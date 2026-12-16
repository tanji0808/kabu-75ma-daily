"""2026-12-16：IRトレードの「上方修正」のしきい値（今 +15%）を変えた IR の取引一覧を作る（ir_rev05.pkl・ir_rev10.pkl）。"""
exec(open('/home/claude/bt18/nh_ir.py').read())
import ir_rules as _ir
_orig=_ir.good_news
for th,nm in ((0.05,'ir_rev05.pkl'),(0.10,'ir_rev10.pkl'),(0.15,'ir_rev15.pkl')):
    def g(ev,th=th):
        k=ev.get('kind') or ''
        if k=='業績修正' and (ev.get('rev') or -9)>=th: return f'上方修正 {ev["rev"]:.2f}'
        return _orig(ev)
    _ir.good_news=g
    I=ir(); I.to_pickle('/home/claude/bt18/'+nm); print(nm,len(I),round(I.ret.mean()*100,2),round((I.ret>0).mean()*100))
