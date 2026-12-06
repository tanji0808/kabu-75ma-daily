exec(open('/home/claude/bt18/feat.py').read())
S=load_src()
for k in ('RB','GD'):
    d=add(S[k])
    d['vb']=pd.cut(d.vix,[0,20,30,40,100]); d['tb']=pd.cut(d.t200,[-1,-0.2,-0.1,0,1])
    print(k,'VIX'); print(d.pivot_table(index='vb',columns='P',values='ret',aggfunc=['mean','size'],observed=False).round(3).to_string())
    print(k,'TOPIX/200MA'); print(d.pivot_table(index='tb',columns='P',values='ret',aggfunc=['mean','size'],observed=False).round(3).to_string())
