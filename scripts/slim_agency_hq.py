import os,re,sys
HQ=sys.argv[1]  # .../source/src/agency-hq
SRC=os.path.dirname(HQ)
exts=['','.jsx','.js','.ts','.tsx','.css','/index.js','/index.jsx','/index.ts']
def resolve(spec, frm):
    if spec.startswith('@/'): base=os.path.join(SRC, spec[2:])
    elif spec.startswith('.'): base=os.path.normpath(os.path.join(os.path.dirname(frm), spec))
    else: return None
    for e in exts:
        p=base+e
        if os.path.isfile(p): return p
    return None
pat=re.compile(r"""(?:import\s[^'"]*?from\s*|import\s*\(\s*|import\s+|export\s[^'"]*?from\s*)['"]([^'"]+)['"]""")
start=[os.path.join(HQ,f) for f in ('Mount.jsx','AgencyHQApp.jsx','HudUrlSync.jsx','agency-hq.css')]+[os.path.join(HQ,'server','registry.server.ts')]
seen=set(); stack=list(start)
while stack:
    f=stack.pop()
    if f in seen or not os.path.isfile(f): continue
    seen.add(f)
    if f.endswith('.css'):
        for m in re.finditer(r"@import\s+['\"]([^'\"]+)['\"]", open(f).read()):
            r=resolve(m.group(1),f); r and stack.append(r)
        continue
    for m in pat.finditer(open(f,encoding='utf-8').read()):
        r=resolve(m.group(1),f)
        if r and r.startswith(SRC): stack.append(r)
allf=[os.path.join(d,x) for d,_,fs in os.walk(HQ) for x in fs]
unused=[f for f in allf if f not in seen]
print(len(allf),'files,',len(seen),'reachable,',len(unused),'unused')
print(sum(os.path.getsize(f) for f in unused)//1024,'KB unused of',sum(os.path.getsize(f) for f in allf)//1024,'KB')
for f in sorted(unused): print(' ',os.path.relpath(f,HQ))
if '--delete' in sys.argv:
    for f in unused: os.remove(f)
    for d,dirs,fs in sorted(os.walk(HQ), reverse=True):
        if not os.listdir(d): os.rmdir(d)
