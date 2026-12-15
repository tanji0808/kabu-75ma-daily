import pickle, numpy as np, pandas as pd
P = pickle.load(open('/home/claude/jqp/prices.pkl', 'rb'))
S = pickle.load(open('/home/claude/pre/S21.pkl', 'rb'))
out = {}
for side in ('新高値', 'IPO', 'IR', 'RB'):
    for kind, x in (("up", .05), ("up", .10), ("dn", .05)):
        rows = []
        for r in S[side].itertuples():
            df = P.get(str(r.code))
            if df is None or pd.isna(r.ret): continue
            idx = df.index
            try:
                i = idx.get_loc(pd.Timestamp(r.entry)); j = idx.get_loc(pd.Timestamp(r.exit))
            except KeyError:
                continue
            o = df.Open.to_numpy(float); c = df.Close.to_numpy(float); pE = o[i]
            if not pE > 0: continue
            pX = pE * (1 + r.ret)
            for k in range(i, j - 1):
                if (c[k] >= pE * (1 + x)) if kind == "up" else (c[k] <= pE * (1 - x)):
                    pa = o[k + 1]
                    if pa > 0:
                        rows.append(dict(code=r.code, signal=idx[k].strftime('%Y-%m-%d'), entry=idx[k + 1].strftime('%Y-%m-%d'),
                                         exit=str(r.exit)[:10], ret=pX / pa - 1, prio=0.0, side='ADD', cost=0.002,
                                         bentry=str(r.entry)[:10], bside=side))
                    break
        out[(side, kind + str(int(x * 100)))] = pd.DataFrame(rows)
        print(side, kind, x, len(rows))
pickle.dump(out, open('/home/claude/pre/adds.pkl', 'wb'))
