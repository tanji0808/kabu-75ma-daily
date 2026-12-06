exec(open('/home/claude/bt18/var9.py').read().split("base=run9(")[0])
A1=pickle.load(open(D18+'exits_alt.pkl','rb')); A2=pickle.load(open(D18+'exits_alt2.pkl','rb'))
run9('土台＋月末月初10%')
G=A1[('GD',0.15,0.1)]
for lab,rbk in (('RB 5日・25日線で利確',('RB',0.03,0.1,0.0,5)),('RB 5日・25日線−5%',('RB',0.03,0.1,-0.05,5)),('RB 5日・25日線−10%',('RB',0.03,0.1,-0.1,5)),('RB 4日・25日線で利確',('RB',0.03,0.1,0.0,4))):
    run9('GD利確15%＋'+lab,{'GD':G,'RB':A2[rbk]})
run9('GD利確15%だけ',{'GD':G})
