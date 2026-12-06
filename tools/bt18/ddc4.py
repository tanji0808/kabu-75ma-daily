exec(open("/home/claude/bt18/ddc3.py").read().split("rows=[]\nfor lev")[0])
import itertools
rows=[]
for lev,rbc,nhc,irc in itertools.product((0.7,0.8,0.9,1.0),(0.15,0.2,0.25),(0.2,0.3),(None,0.3)):
    caps={'RB':rbc,'新高値':nhc}
    if irc: caps['IR']=irc
    r,t=C3(caps,lev); rows.append(dict(使う割合=lev,RB=rbc,NH=nhc,IR=irc,**{a:r[a] for a in ('計','落込','期1_08_13','期2_14_19','期3_20_26','負け年','最悪年')}))
R=pd.DataFrame(rows); pd.set_option('display.width',250)
print(R[R.落込>=-520].sort_values('計',ascending=False).head(12).to_string(index=False))
