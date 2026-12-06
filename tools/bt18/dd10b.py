exec(open('/home/claude/bt18/dd10.py').read())
S,sh=CF['休む']
for lv in (1.0,0.8,0.65,0.5): ev(f'休む 信用{lv}倍(元手のまま)',S,sh,lev=lv)
c2={'RB':0.30,'GD':0.40,'新高値':0.30,'IR':0.30,'IPO':0.25}
c3={'RB':0.20,'GD':0.30,'新高値':0.20,'IR':0.20,'IPO':0.15}
ev('休む 手法ごと上限きつめ',S,sh,caps=c2); ev('休む 上限さらにきつめ',S,sh,caps=c3)
ev('休む 上限きつめ+信用1.0',S,sh,caps=c2,lev=1.0)
ev('休む 上限きつめ+含み損8%で半分',S,sh,caps=c2,mb=(0.08,0.5))
