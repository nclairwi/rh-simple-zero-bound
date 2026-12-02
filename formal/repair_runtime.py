"""Restore mandatory Lean 4.35 server sections from checksum-pinned archives."""
from setup_runtime import ASSETS,ROOT
import hashlib,io,tarfile,urllib.request,shutil,zstandard,json
class NetworkChain(io.RawIOBase):
 def __init__(self,items):self.items=iter(items);self.current=None;self.h=None;self.digest=None
 def readable(self):return True
 def readinto(self,b):
  while True:
   if self.current is None:
    try:name,url,self.digest=next(self.items)
    except StopIteration:return 0
    print('Reading',name,flush=True);self.current=urllib.request.urlopen(url,timeout=90);self.h=hashlib.sha256()
   n=self.current.readinto(b)
   if n:self.h.update(memoryview(b)[:n]);return n
   assert self.h.hexdigest()==self.digest,(self.h.hexdigest(),self.digest)
   print('Digest verified',flush=True);self.current.close();self.current=None

def extract(items,dest,strip=False):
 n=total=0;raw=io.BufferedReader(NetworkChain(items))
 with zstandard.ZstdDecompressor().stream_reader(raw,closefd=False) as stream:
  with tarfile.open(fileobj=stream,mode='r|') as tar:
   for m in tar:
    if not m.isfile() or not m.name.endswith('.olean.server'):continue
    parts=m.name.split('/')[1 if strip else 0:];out=dest.joinpath(*parts)
    assert '..' not in parts and out.is_relative_to(dest)
    out.parent.mkdir(parents=True,exist_ok=True)
    with tar.extractfile(m) as src,out.open('wb') as dst:shutil.copyfileobj(src,dst)
    n+=1;total+=m.size
  while stream.read(1048576):pass
 while raw.read(1048576):pass
 print('Restored',dest,n,total,flush=True);return n,total
report={}
report['lean']=extract(ASSETS[:1],ROOT/'lean',True)
report['runtime']=extract(ASSETS[1:4],ROOT/'runtime')
report['zeta']=extract(ASSETS[4:],ROOT/'runtime/deps/zeta')
(ROOT/'server-repair.json').write_text(json.dumps(report,indent=2))
