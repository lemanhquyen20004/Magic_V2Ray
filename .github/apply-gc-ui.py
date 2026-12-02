import base64,zlib,json,hashlib,subprocess
from pathlib import Path
payload=Path('.github/gc-ui-delta.b64').read_bytes()
assert hashlib.sha256(payload).hexdigest()=='a1cd2b05992cceea14e15af16eb3daa2b557f56660c975e343ee5a448d796adc','Delta integrity mismatch'
ops=json.loads(zlib.decompress(base64.b64decode(payload)))
paths=set()
exts=('.md','.java','.aidl','.xml','.js','.html','.css','.sh','.gradle','.prop','.yaml','.h','.c','.cpp')
for entry in subprocess.check_output(['git','ls-files','--stage','-z']).decode().split('\0'):
    if not entry: continue
    meta,k=entry.split('\t',1)
    if meta.startswith('160000 ') or k in ('.github/workflows/ci.yml','.github/gc-ui-delta.b64','.github/apply-gc-ui.py'): continue
    p=Path(k)
    new=k.replace('com/huskydg/magicv2ray','com/gacon/gcv2ray')
    d=p.read_bytes()
    if k.endswith(exts):
        d=d.replace(b'com.huskydg.magicv2ray',b'com.gacon.gcv2ray').replace(b'com/huskydg/magicv2ray',b'com/gacon/gcv2ray').replace(b'Magic V2Ray',b'GC V2Ray')
    q=Path(new)
    if q!=p:
        q.parent.mkdir(parents=True,exist_ok=True)
        p.rename(q)
    if q.read_bytes()!=d: q.write_bytes(d)
    paths.add(new)
for k,changes in ops.items():
    p=Path(k)
    src=p.read_bytes().decode().splitlines(keepends=True) if p.exists() else []
    for i,j,t in reversed(changes): src[i:j]=[t]
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_bytes(''.join(src).encode())
    paths.add(k)
digest=hashlib.sha256(''.join(k+'\0'+hashlib.sha256(Path(k).read_bytes()).hexdigest()+'\n' for k in sorted(paths)).encode()).hexdigest()
assert len(paths)==442 and digest=='33d3b774519c92f5ac9552cc4906d6957d491d01809a1e7f889744788f352ab9',f'Source verification failed: {len(paths)} {digest}'
print('GC V2Ray source verified against local test archive.')
