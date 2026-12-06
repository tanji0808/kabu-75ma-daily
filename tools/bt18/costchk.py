exec(open('/home/claude/bt18/rb2516.py').read().split("R={}")[0])
for k,v in S.items(): print(k, len(v), v.columns.tolist()[:14])
