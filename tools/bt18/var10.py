exec(open('/home/claude/bt18/var7.py').read().split("run7('土台')")[0])
ALT=pickle.load(open(D18+'exits_alt2.pkl','rb'))
def prep(k,d):
    d=d.copy(); d['side']=k if k!='IPO' else 'IPO'
    d['vix']=prior(MAC.vix,d.signal if k!='GD' else d.signal,1)
    d['t60']=prior(T60,d.signal,1 if k=='GD' else 0)
    d['mpl']=prior(w,d.entry if k!='GD' else d.signal)
    if k=='GD': d['tv20']=1e8
    return d
def run9(name,swap={}):
    S={}
    for k,v in A.items():
        if k in swap: v=prep(k,swap[k])
        m=np.ones(len(v)); cx=np.ones(len(v)); b=BASE(k,v)
        if 'mult' in b: m=m*b['mult']
        e_=RBX(k,v)
        if 'capx' in e_: cx=e_['capx']
        S[k]=v.assign(mult=m,capx=cx)
    S['TM']=TM.assign(mult=1.0,capx=1.0,tv20=np.inf); use=list(PUSE)+['TM']; un=dict(UN,TM=0.10)
    r,t,y=sim(S,1.5e7,use,un,mx={'TM':1},lev=1.3,cap_per=3e6,short=SH0)
    print(f'{name:34s}',{a:r[a] for a in ('計','落込','期1_08_13','期2_14_19','期3_20_26','負け年','最悪年')},flush=True); return r
base=run9('土台＋月末月初10%')
res=[]
for key,d in ALT.items():
    r=run9(str(key),{key[0]:d}); res.append((key,r))
B=(base['期1_08_13'],base['期2_14_19'],base['期3_20_26'])
print('=== 3期間すべてで土台より良いもの')
for key,r in res:
    if r['期1_08_13']>=B[0] and r['期2_14_19']>=B[1] and r['期3_20_26']>=B[2]: print(key,{a:r[a] for a in ('計','落込','期1_08_13','期2_14_19','期3_20_26','負け年','最悪年')})
