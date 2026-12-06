exec(open('/home/claude/bt18/var4.py').read().split("runc('土台'")[0])
ma=TPX.rolling(200).mean(); slope=ma/ma.shift(20)-1
below=(TPX<ma).astype(float); share=below.rolling(120).mean()
REG={'弱気A（200日線の下＆線が下向き）':((TPX<ma)&(slope<0)).astype(float),
     '弱気B（半年の7割以上が200日線の下）':(share>=0.7).astype(float),
     '弱気C（200日線の下）':below}
base=lambda k,d:{'capx':np.where((d.mpl<=-10).values,2.0,1.0)} if k=='RB' else {}
def mk(reg,mult):
    def f(k,d):
        b=base(k,d); bear=prior(reg,d.entry if k!='GD' else d.signal,1)==1
        if k in mult: b['mult']=np.where(bear,mult[k],1.0)
        return b
    return f
runc('土台（今のルール）',base)
for nm,reg in REG.items():
    print('---',nm,'の割合',round(reg[reg.index>='2008-05'].mean()*100),'%')
    for lab,mult in (('新高値なし',{'新高値':0.0}),('リバウンド半分',{'RB':0.5}),('新高値なし・リバウンド半分',{'新高値':0.0,'RB':0.5}),
                     ('IR1.5倍',{'IR':1.5}),('新高値なし・リバウンド半分・IR1.5倍',{'新高値':0.0,'RB':0.5,'IR':1.5}),('IPOなし',{'IPO':0.0})):
        runc(f'{nm[:3]} {lab}',mk(reg,mult))
