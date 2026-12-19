import pandas as pd,numpy as np,pickle
A,R=pickle.load(open('wide_res.pkl','rb'))
V=pd.read_pickle('/home/claude/bt18/val.pkl')
def vget(k,code,d):
    M=V[k]
    if code not in M.columns: return np.nan
    i=M.index.searchsorted(d,side='right')-1
    return M[code].values[i] if i>=0 else np.nan
b=R['今のルール']
A['r']=[x[0] if x else np.nan for x in b]; A['d']=[x[1] if x else np.nan for x in b]; A['w']=[x[2] if x else np.nan for x in b]
X=A[A.kind=='brk'].dropna(subset=['r']).copy()
for k in ('PBR','DY','PREL','FS'): X[k]=[vget(k,c,d) for c,d in zip(X.code,X.signal)]
X['y']=X.signal.dt.year
def show(lab,s):
    per=lambda a,b_: s[(s.y>=a)&(s.y<b_)].r.mean()*100
    print(f'{lab:34s} {len(s):5d}回 1回{s.r.mean()*100:+.2f}% 勝率{(s.r>0).mean()*100:.0f}% 1日{s.r.sum()/s.d.sum()*100:+.3f}% 3期間 {per(2008,2014):+.2f}/{per(2014,2020):+.2f}/{per(2020,2027):+.2f}')
show('ブレイク全部',X)
show(' 幅10%未満',X[X.w<0.10]); show(' 幅10%以上',X[X.w>=0.10])
show(' PBR1.07未満',X[X.PBR<1.07]); show(' 配当2.3%以上',X[X.DY>=2.3]); show(' 業種比PER0.95未満',X[X.PREL<0.95])
show(' 3つ全部（空いたお金と同じ）',X[(X.PBR<1.07)&(X.DY>=2.3)&(X.PREL<0.95)])
show(' PBR2以上（割高）',X[X.PBR>=2]); show(' 割高点数1以上',X[X.FS>=1])
show(' PBR1.07未満＆幅10%未満',X[(X.PBR<1.07)&(X.w<0.10)])
I=A[A.kind=='idle'].dropna(subset=['r']); I=I.assign(y=I.signal.dt.year); show('（参考）空いたお金の候補',I)
