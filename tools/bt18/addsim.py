"""2026-12-15：買い増し（ピラミッディング）を、ai3.py の基準（sim4・2516の保険・税引き複利）に入れて比べる。
買い増しは優先度が一番最後（その日の新しい合図をすべて入れたあと、お金が残っていれば）。元の取引が実際に持たれている時だけ。"""
import sys, os, pickle
MODE=sys.argv[1]; sys.argv=['x','0']
src=open('/home/claude/bt18/ai3.py').read().split("grp=sys.argv[1]")[0]
src=src.replace("('GD','KR','TM','RB','IPO','新高値','IR')","('GD','KR','TM','RB','IPO','新高値','IR','ADD')").replace("'GD':10,'TM':1}","'GD':10,'TM':1,'ADD':99}")
old="            if cnt.get(r.side,0)>=mx[r.side] or r.code in codes: continue\n"
assert old in src
src=src.replace(old,"""            if cnt.get(r.side,0)>=mx[r.side] or (r.code in codes and r.side!='ADD'): continue
            if r.side=='ADD':
                if not any(q[0]==r.code and q[4]==r.bentry and q[3]==r.bside for q in op): continue
                if IDLE and used>B*(1-IDLE): continue
""")
IDLE=0.0
exec(src)
_ns={}; exec(open('/home/claude/bt18/methods.py').read(),_ns)   # 今のルール（v21）にそろえる：IPO −15%/+30%・窓あけ下げ 利確なし/−15%
def _patch(base,new):
    k=['code','signal']; return base.drop(columns=['ret','exit']).merge(new[k+['ret','exit']],on=k,how='left')
S['IPO']=_patch(S['IPO'],_ns['ipo'](stop=0.15,tp=0.30)); S['GD']=_patch(S['GD'],_ns['gd'](tp=None,stop=0.15)[0])
ADDS=pickle.load(open('/home/claude/pre/adds.pkl','rb'))
def run(nm, keys, idle=0.0):
    global IDLE, useP, unP, S
    IDLE=idle
    d=pd.concat([ADDS[k].assign(mult=unP[k[0]]) for k in keys])
    S['ADD']=d
    ub,nb=useP,unP; useP=useP+['ADD']; unP=dict(unP,ADD=1.0)
    ev(nm)
    useP,unP=ub,nb
V={'0':None,
   '1':('新高値 +10%で増す',[('新高値','up10')],0.0),
   '2':('新高値 +10%・余り30%以上の時だけ',[('新高値','up10')],0.30),
   '3':('新高値 +5%で増す',[('新高値','up5')],0.0),
   '4':('新高値・IPO・IR +10%で増す',[('新高値','up10'),('IPO','up10'),('IR','up10')],0.0),
   '5':('リバウンド −5%で増す（ナンピン）',[('RB','dn5')],0.0),
   '6':('新高値 +10%・余り50%以上の時だけ',[('新高値','up10')],0.50)}
if MODE=='0': ev('今（v21・買い増しなし）')
else:
    nm,keys,idle=V[MODE]; run(nm,keys,idle)
