exec(open('/home/claude/bt18/pool.py').read())
MAC=pd.read_csv('/home/claude/k18/data/macro.csv.gz',index_col=0,parse_dates=True)
def prior(s,dates,lag=1):
    s=s.dropna(); d=pd.to_datetime(pd.Series(dates))-pd.Timedelta(days=lag)
    i=np.searchsorted(s.index.values,d.values,side='right')-1
    return np.where(i>=0,s.values[np.clip(i,0,None)],np.nan)
T200=TPX/TPX.rolling(200).mean()-1; T60=TPX/TPX.shift(60)-1; T20=TPX/TPX.shift(20)-1
def add(d,col='signal'):
    d=d.copy(); d['vix']=prior(MAC.vix,d[col]); d['spx1']=prior(MAC.spx.pct_change()*100,d[col],0)
    d['t200']=prior(T200,d[col],0); d['t60']=prior(T60,d[col],0); d['t20']=prior(T20,d[col],0)
    d['P']=pd.cut(d[col].str[:4].astype(int),[2007,2013,2019,2026],labels=['08-13','14-19','20-26'])
    return d
