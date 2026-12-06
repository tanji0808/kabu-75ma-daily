exec(open('/home/claude/bt18/regime.py').read().split("runc('土台（今のルール）'")[0])
runc('土台',base)
for th in (0.6,0.7,0.8):
    reg=(share>=th).astype(float)
    for mu in (1.3,1.5,2.0):
        runc(f'弱気B{th} IR×{mu}',mk(reg,{'IR':mu}))
    runc(f'弱気B{th} IR×1.5・RB半分',mk(reg,{'IR':1.5,'RB':0.5}))
