exec(open('/home/claude/bt18/ai2.py').read().split("if __name__")[0])
M=pd.read_csv('/home/claude/k18/data/jq/margin_interest.csv.gz',usecols=['Date','PubDate','Code','ShrtVol','LongVol'])
M['code']=M.Code.astype(str).str[:4]; M['Date']=pd.to_datetime(M.Date)
M['use']=pd.to_datetime(M.PubDate).fillna(M.Date+pd.Timedelta(days=4))+pd.Timedelta(days=1)
M['ratio']=M.LongVol/M.ShrtVol.replace(0,np.nan); M=M.sort_values('use')
x=sh.copy(); x['sd']=pd.to_datetime(x.signal); x['_i']=range(len(x)); x=x.sort_values('sd')
m=pd.merge_asof(x,M[['use','code','ratio']],left_on='sd',right_on='use',by='code',direction='backward',tolerance=pd.Timedelta(days=20)).sort_values('_i')
sh0=sh
ev('今')
for th in (6,8,4):
    sh=sh0[~(m.ratio.values>=th)]; ev(f'信用倍率{th}以上の空売りを外す')
sh=sh0
