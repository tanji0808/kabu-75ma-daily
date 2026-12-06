exec(open("/home/claude/bt18/mc2.py").read().split("# 個人A")[0])
import time
mac=pd.read_csv('/home/claude/k18/data/macro.csv.gz',index_col=0,parse_dates=True).vix.shift(1)
SHf=SH0[~(mac.reindex(pd.to_datetime(SH0.entry),method='ffill').values>=32)]
def mk(rb_t,gd_n):
    S=dict(SP)
    S['RB']=SP['RB'].assign(mult=np.where((SP['RB'].n200<0)&(SP['RB'].t20x>rb_t),0.0,SP['RB'].mult))
    S['GD']=SP['GD'].assign(mult=np.where(SP['GD'].n200<=gd_n,0.0,SP['GD'].mult)); return S
CF={'現在':(mk(-0.03,-0.20),SH0),'休む':(mk(-0.03,-0.20),SHf),'合わせる':(mk(-0.02,-0.15),SHf.assign(net=SHf.net*0.7,amt=SHf.amt*0.7))}
YRS=[str(v) for v in range(2008,2027)]; out={}
for nm,(S,sh) in CF.items():
    r,t,y=sim2(S,1.5e7,useP,unP,lev=1.3,cap_per=3e6,short=sh,side_cap={'RB':0.30,'GD':0.40}); print(nm,'単純',r['計'],r['落込'],flush=True)
    E=1.5e7; rows=[]; carry=0
    for y_ in YRS:
        _,_,yy=sim2(S,E,useP,unP,lev=1.3,cap_per=3e6,short=sh,side_cap={'RB':0.30,'GD':0.40}); g=yy.get(y_,0); base=g+carry; tx=max(base,0)*0.20315; carry=min(base,0)
        rows.append((y_,E,g,tx,E+g-tx)); E+=g-tx
    out[nm]=rows; print(nm,'複利',round(E/1e4),'最悪年',round(min(r_[2] for r_ in rows)/1e4),flush=True)
pickle.dump(out,open('comp_cmp.pkl','wb'))
