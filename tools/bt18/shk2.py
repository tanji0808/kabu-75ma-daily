exec(open('/home/claude/bt18/dd10.py').read())
S0,sh=CF['休む']
for lv in (1.0,0.8,0.65):
    for X in (1.0,1.5,2.0):
        k=X*1.3/lv
        ev(f'買い{lv}倍 空売りは今の{X}倍',S0,sh.assign(net=sh.net*k,amt=sh.amt*k),lev=lv)
