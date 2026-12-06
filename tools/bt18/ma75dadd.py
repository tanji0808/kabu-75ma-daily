import sys
MODE=sys.argv[1]; sys.argv=['x','0']
src=open('/home/claude/bt18/ai3.py').read().split("grp=sys.argv[1]")[0]
src=src.replace("('GD','KR','TM','RB','IPO','新高値','IR')","('GD','KR','TM','RB','IPO','新高値','IR','MA')").replace("'GD':10,'TM':1}","'GD':10,'TM':1,'MA':MAMX}")
MAMX=10; FTH=int(__import__('os').environ.get('FTH','0'))
exec(src)
MA=pd.read_pickle('ma75d_sig_f.pkl'); MA=MA[MA.fs>=FTH].drop(columns=['PBR','FS','DY','PREL','fs','net','y'])
S['MA']=MA
if MODE=='0': ev('今（75日線なし）')
for u,mx_ in {'1':[(0.04,10)],'2':[(0.07,10)],'3':[(0.04,20)],'4':[(0.02,20)],'5':[(0.02,10)]}.get(MODE,[]):
    MAMX=mx_; unP2=dict(unP); unP2['MA']=u
    _ev_use=useP+['MA']
    # ev は useP/unP をグローバルで見るので差し替える
    useP_bak,unP_bak=useP,unP; useP=_ev_use; unP=unP2
    ev(f'75日線（下向きから）を追加 1回{int(u*100)}%・最大{mx_}銘柄（優先度は一番最後）')
    useP,unP=useP_bak,unP_bak
