import sys
MODE=sys.argv[1]; sys.argv=['x','0']
exec(open('/home/claude/bt18/ai3.py').read().split("grp=sys.argv[1]")[0])
S0=dict(S)
def splitS(n,sides):
    S2=dict(S0)
    for k in sides:
        v=S0[k].copy(); new=[]; fill=[]
        for q in v.itertuples():
            i=DPOS.get(q.entry); j=DPOS.get(q.exit); carr(q.code); o=OPN.get(q.code)
            if i is None or j is None or o is None: new.append(q.ret); fill.append(1); continue
            o1=o[i]; acc=0; f=0
            for kk in range(n):
                ii=i+kk
                if ii>=len(DAYS) or (kk>0 and ii>=j): continue
                ok=o[ii]
                if not (ok>0 and o1>0): continue
                acc+=((1+q.ret)*o1/ok-1)/n; f+=1/n
            new.append(acc); fill.append(f)
        v['ret']=new; v['cost']=v.cost*np.array(fill); S2[k]=v
        print(k,'平均約定割合',round(np.mean(fill),3),'平均リターン 前',round(S0[k].ret.mean()*100,2),'後',round(np.mean(new)*100,2),flush=True)
    return S2
TR=['新高値','IPO','IR']
if MODE=='a':
    S=splitS(2,TR); ev('A 順張り3手法を2日に分割')
if MODE=='b':
    S=splitS(3,TR); ev('A 順張り3手法を3日に分割')
if MODE=='c':
    S=splitS(3,TR+['空売り'] if False else TR+[]); 
    S=splitS(3,TR); 
