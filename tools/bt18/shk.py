exec(open('/home/claude/bt18/dd10.py').read())
S0,sh=CF['休む']
for k in (0.0,1.0,1.5,2.0):
    ev(f'空売りを{k}倍',S0,sh.assign(net=sh.net*k,amt=sh.amt*k))
# 2516を信用売り（2018-02〜）
IX=pd.read_pickle('IX.pkl')
