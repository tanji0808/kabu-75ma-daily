exec(open('/home/claude/bt18/var11.py').read().split("run9('土台＋月末月初10%')")[0])
G=A1[('GD',0.15,0.1)]; RB5=A2[('RB',0.03,0.1,-0.05,5)]
NEW={'GD':G,'RB':RB5}
run9('新（月末月初・GD15%・RB5日）',NEW)
IA=pd.read_pickle(D18+'ir_all.pkl')
run9('新＋IRを全市場に',dict(NEW,IR=IA))
for mx in (25,30):
    pass
