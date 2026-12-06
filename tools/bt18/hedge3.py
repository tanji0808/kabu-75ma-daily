exec(open('/home/claude/bt18/dd3.py').read().split("for caps in (")[0])
PP_=pickle.load(open('/home/claude/jqp/prices.pkl','rb')); E_=PP_['1306']; E_.index=E_.index.strftime('%Y-%m-%d')
def mret(entry,exit,at_open=True):
    try:
        o=E_.Open[entry] if at_open else E_.Close[entry]; c=E_.Close[exit]; return c/o-1
    except KeyError: return np.nan
def hedged(d,h=1.0,at_open=True):
    m=np.array([mret(a,b,at_open) for a,b in zip(d.entry,d.exit)])
    return d.assign(ret=d.ret-h*np.nan_to_num(m)-0.001*h)
SP0={k:v.copy() for k,v in SP.items()}
def run(name,hed={},caps={'RB':0.30,'GD':0.40},shk=1.0,lev=1.3):
    global SH0
    for k in SP: SP[k]=SP0[k]
    for k,h in hed.items(): SP[k]=hedged(SP0[k],h,at_open=(k!='KR'))
    keep=SH0; SH0=keep.assign(net=keep.net*shk,amt=keep.amt*shk)
    try: r,t=P2(caps=caps,lev=lev)
    finally: SH0=keep
    print(f'{name:36s}',{a:r[a] for a in ('計','落込','期1_08_13','期2_14_19','期3_20_26','負け年','最悪年')},flush=True); return r,t
run('今（A案の前）')
run('RBをTOPIXで守る（同じ金額を売る）',{'RB':1.0})
run('RB・GDをTOPIXで守る',{'RB':1.0,'GD':1.0})
run('RB・GDを半分守る',{'RB':0.5,'GD':0.5})
run('全部の買いをTOPIXで守る',{k:1.0 for k in ('RB','GD','新高値','IR','IPO')})
run('全部の買いを半分守る',{k:0.5 for k in ('RB','GD','新高値','IR','IPO')})
