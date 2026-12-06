exec(open('/home/claude/bt18/nh_ir.py').read())
import time; t0=time.time()
S=fund_series(); print('fund',time.time()-t0)
codes=[c for c in U if c in P]; D=pd.DatetimeIndex(TD)
C=pd.DataFrame({c:P[c].Close for c in codes}).reindex(D)
def step(ix):
    m={}
    for c in codes:
        x=S.get(c)
        if not x: continue
        s=pd.Series([v[ix] for v in x[1]],index=pd.to_datetime(x[0]))
        s=s[~s.index.duplicated(keep='last')].astype(float)
        m[c]=s.reindex(D.union(s.index)).ffill().reindex(D)
    return pd.DataFrame(m).reindex(columns=codes)
EPS,BPS,DIV=step(0),step(1),step(2)
PER=(C/EPS.where(EPS>0)); PBR=C/BPS.where(BPS>0); DY=DIV/C*100
SC=sectors(); sec=pd.Series({c:SC.get(c,(None,None))[0] for c in codes})
PV=PER.where((PER>0)&(PER<200))
MED=pd.DataFrame({s:PV[sec[sec==s].index].median(axis=1) for s in sec.dropna().unique()})
PREL=PER/ MED[sec.reindex(codes).values].set_axis(codes,axis=1)
FS=((PREL>=1.39).astype(int)+(PREL>=2.57).astype(int)+(PBR>=2.08).astype(int)+(DY<0.91).astype(int)-((PREL<0.87)&(EPS>0)).astype(int)-(DY>=1.93).astype(int))
pickle.dump(dict(PER=PER.astype('float32'),PBR=PBR.astype('float32'),DY=DY.astype('float32'),PREL=PREL.astype('float32'),FS=FS.astype('int8'),EPSNEG=(EPS<=0)),open('/home/claude/bt18/val.pkl','wb'))
print('done',time.time()-t0)
