exec(open('/home/claude/bt18/nh_ir.py').read())
OUT={}
for hd in (4,5,6,7):
    for tpd in (-0.10,-0.05,0.0):
        OUT[('RB',0.03,0.10,tpd,hd)]=rb(tp_dev=tpd,limit=0.03,stop=0.10,hold=hd); print('RB',hd,tpd,flush=True)
for tp,st in ((0.15,0.12),(0.20,0.10),(0.20,0.12),(0.15,0.08)):
    g,_=gd(tp=tp,stop=st); OUT[('GD',tp,st)]=g; print('GD',tp,st,flush=True)
pickle.dump(OUT,open('/home/claude/bt18/exits_alt2.pkl','wb'))
