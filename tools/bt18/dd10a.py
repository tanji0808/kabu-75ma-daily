exec(open('/home/claude/bt18/dd10.py').read())
S,sh=CF['休む']; S2,sh2=CF['合わせる']
ev('休む',S,sh); ev('合わせる',S2,sh2)
for k in (0.75,0.5,0.35): ev(f'休む 全体{k:.0%}サイズ',S,sh.assign(net=sh.net*k,amt=sh.amt*k),lev=1.3*k,cap=3e6*k) if False else ev(f'休む 全体{k:.0%}サイズ',S,sh,C=1.5e7*k)
for th in (0.05,0.08,0.10):
    for mm in (0.5,0.0): ev(f'休む 含み損{th:.0%}で新規×{mm}',S,sh,mb=(th,mm))
