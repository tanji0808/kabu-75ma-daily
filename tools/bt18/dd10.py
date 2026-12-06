exec(open("/home/claude/bt18/comp_mtm.py").read().split("\nYRS=")[0])
src=open('/home/claude/bt18/pool2.py').read().split('\n',1)[1].replace('def sim2(','def sim3(').replace('brake=None,','brake=None,mbrake=None,')
old="""        amt=r.amt*m"""
new="""        if mbrake:
            Dp=prevday(r.entry); un=0.0
            for q in op:
                cs=CL.get(q[0]); 
                if cs is None: continue
                c=cs.get(Dp); o=OP.get(q[0],{}).get(q[4])
                if c and o and Dp>=q[4]: un+=q[2]*(c/o-1)
            rp=sum(v for e,v in real if e<=r.entry)+(ccum[np.searchsorted(cdates,r.entry,side='right')-1] if len(cdates) and np.searchsorted(cdates,r.entry,side='right')>0 else 0)
            eqv=rp+un; MB['pk']=max(MB['pk'],eqv)
            if MB['pk']-eqv>=mbrake[0]*C: m=mbrake[1]
        amt=r.amt*m"""
src=src.replace(old,new,1)
DS=DAYS.strftime('%Y-%m-%d'); 
def prevday(d):
    i=np.searchsorted(DS,d)-1; return DS[max(i,0)]
CL={};OP={}
for k,v in PX.items():
    v2=v.copy(); v2.index=v2.index.strftime('%Y-%m-%d'); CL[k]=v2.Close.to_dict(); OP[k]=v2.Open.to_dict()
MB={'pk':0.0}
exec(src)
def ev(nm,S,sh,C=1.5e7,lev=1.3,cap=3e6,caps={'RB':0.30,'GD':0.40},mb=None,mx=None):
    MB['pk']=0.0
    r,t,yy=sim3(S,C,useP,unP,lev=lev,cap_per=cap,short=sh,side_cap=caps,mbrake=mb,mx=mx)
    d=mtm(t,C); eq=d.cumsum(); all_=(eq-eq.cummax()).min()
    w=[]
    for y_ in range(2008,2027):
        e=d[d.index.year==y_].cumsum(); w.append((e-e.cummax()).min())
    w=np.array(w)/C*100
    print(f'{nm:30s} 計{r["計"]:>6} 年平均{r["計"]/18.5/C*1e6:5.1f}%  含み込み落込{all_/1e4:6.0f}({all_/C*100:5.1f}%)  年内最大含み損 最悪{w.min():5.1f}% 15%超え{int((w<-15).sum())}年 10%超え{int((w<-10).sum())}年  {r["期1_08_13"]}/{r["期2_14_19"]}/{r["期3_20_26"]}',flush=True)
    return r,t
