src=open('/home/claude/bt18/corp_vs.py').read().split("import pickle")[0]
exec(src)
import pickle
A,B=pickle.load(open('corp_vs.pkl','rb'))
C,ec=pers(2.5e7)
pickle.dump(C,open('corp_vs_25.pkl','wb'))
for (ra,_),(rb,_),rc in [(A,B,C)]:
    for a,b,c in zip(ra,rb,rc):
        y=a[0]; ea=a[1]+a[2]-a[3]; eb=b[1]+b[2]-b[3]; ec_=c[1]+c[2]-c[3]
        print(y, round(ea/1e4), round(eb/1e4), round(ec_/1e4), round(c[4]/1e4), round(c[4]/c[1]*100,1))
