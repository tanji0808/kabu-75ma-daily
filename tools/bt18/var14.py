exec(open('/home/claude/bt18/final2.py').read().split("r,t,y=sim(SP,1.5e7")[0])
def gc(name,S):
    r,t,y=sim(S,5e7,useC,unC,mx={'TM':1},liq=0.05); print(f'{name:30s}',{a:r[a] for a in ('計','落込','期1_08_13','期2_14_19','期3_20_26','負け年','最悪年')},flush=True)
gc('法人 新ルール（新高値は月1回見直し）',SC)
S2=dict(SC); S2['新高値']=SP['新高値'].assign(mult=1.0); gc('法人 新高値を毎日見直し',S2)
