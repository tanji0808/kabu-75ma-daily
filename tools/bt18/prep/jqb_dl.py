import subprocess, json, os, concurrent.futures as cf
R='tanji0808/kabu-75ma-daily'
rels=json.loads(subprocess.run(['gh','api',f'repos/{R}/releases?per_page=50'],capture_output=True,text=True).stdout)
jobs=[]
for r in rels:
    if not r['tag_name'].startswith('jq-'): continue
    out=subprocess.run(['gh','api','--paginate',f"repos/{R}/releases/{r['id']}/assets?per_page=100",'-q','.[] | [.id,.name,.size] | @tsv'],capture_output=True,text=True).stdout
    for line in out.strip().splitlines():
        i,n,s=line.split('\t')
        if n.startswith('derivatives__bars__daily__options__') and not n.startswith('derivatives__bars__daily__options__225'): continue  # 個別株オプションは後回し
        grp=n.split('__historical__')[0].split('__live__')[0]
        d=f'/home/claude/jqb/{grp}'; os.makedirs(d,exist_ok=True); p=f'{d}/{n}'
        if os.path.exists(p) and os.path.getsize(p)==int(s): continue
        jobs.append((i,p))
print('ダウンロード', len(jobs), flush=True)
def get(j):
    i,p=j
    with open(p,'wb') as f: r=subprocess.run(['gh','api','-H','Accept: application/octet-stream',f'repos/{R}/releases/assets/{i}'],stdout=f)
    return r.returncode
with cf.ThreadPoolExecutor(8) as ex: rc=list(ex.map(get,jobs))
print('失敗',sum(1 for x in rc if x))
