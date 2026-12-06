exec(open('/home/claude/bt18/nh_ir.py').read())
import itertools
OUT={}
for st,tp in itertools.product((0.08,0.10,0.12),(0.25,0.30,0.40)):
    OUT[('IPO',st,tp)]=ipo(stop=st,tp=tp); print('IPO',st,tp,flush=True)
for st,hd in itertools.product((0.08,0.10,0.12),(40,60,80)):
    OUT[('IR',st,hd)]=ir(stop=st,hold=hd); print('IR',st,hd,flush=True)
for tp,st in ((0.08,0.08),(0.10,0.10),(0.12,0.12),(0.15,0.10),(0.10,0.15)):
    g,_=gd(tp=tp,stop=st); OUT[('GD',tp,st)]=g; print('GD',tp,st,flush=True)
for lim,st,tpd,hd in itertools.product((0.03,0.05),(0.10,0.15),(-0.10,-0.05),(3,5)):
    OUT[('RB',lim,st,tpd,hd)]=rb(tp_dev=tpd,limit=lim,stop=st,hold=hd); print('RB',lim,st,tpd,hd,flush=True)
pickle.dump(OUT,open('/home/claude/bt18/exits_alt.pkl','wb'))
