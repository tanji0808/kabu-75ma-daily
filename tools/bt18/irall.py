exec(open('/home/claude/bt18/nh_ir.py').read())
os.environ['IR_EV']='bt_all/ir_events.csv.gz'
I=ir(); I.to_pickle('/home/claude/bt18/ir_all.pkl'); print(len(I),round(I.ret.mean()*100,2))
print(I.groupby(I.signal.str[:4]).ret.agg(['size','mean']).round(3).T.to_string())
