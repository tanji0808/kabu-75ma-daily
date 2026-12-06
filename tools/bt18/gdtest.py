import sys
MODE=sys.argv[1]; sys.argv=['x','0']
exec(open('/home/claude/bt18/ai3.py').read().split("grp=sys.argv[1]")[0])
F=pd.read_pickle('gd_feat.pkl')
G0=S['GD']; S0=dict(S)
def withgd(df,nm):
    global S
    S=dict(S0); S['GD']=df; ev(nm); S=S0
if MODE=='a':
    ev('今')
    keep=G0.index.difference(F[F.r5>-0.067].index); withgd(G0.loc[keep],'5日で−6.7%以上下げていない銘柄は外す')
if MODE=='b':
    for v in (25,28):
        withgd(G0[~(G0.vix<v)],f'VIX{v}未満の日は窓あけ下げをしない')
if MODE=='c':
    g=G0.copy(); r5=F.r5.reindex(g.index)
    g['prio']=(-g.prio.abs() if False else g.prio) + (-r5.fillna(0))*0.5   # 下げ幅＋5日の下げの半分で順位
    withgd(g,'順位を「寄りの下げ幅＋5日の下げ×0.5」に')
