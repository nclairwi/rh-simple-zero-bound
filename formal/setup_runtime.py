"""Install the publicly pinned Lean 4.35 verification runtime in scratch.

Downloads are checked against the upstream worker's release digests. Only
reproducible toolchain/cache files are managed by this script.
"""
from pathlib import Path
import concurrent.futures, hashlib, io, json, os, shutil, tarfile, urllib.request
import zstandard

ROOT=Path(__file__).resolve().parents[2]/'tmp/rh-formal-runtime'
DL=ROOT/'downloads'
ASSETS=[
 ('lean-4.35.0-linux.tar.zst','https://github.com/leanprover/lean4/releases/download/v4.35.0/lean-4.35.0-linux.tar.zst','7289597a44543246c9227b8cae501767e095ce17f6d448b95fc4a8dc97268f6d'),
 *[(f'compact-runtime.tar.zst.part{i:02d}',f'https://github.com/josusanmartin/riemann/releases/download/compact-runtime-build-435-03/compact-runtime.tar.zst.part{i:02d}',h) for i,h in enumerate([
 'a8e86a24c279182b8ff1ffe6e0680cf665ef8298df23f0e2709757f2cfcb1086',
 '0c08c626c8c1dbdd6cfac55eb85fa3216a574afb1c00fe86cf9dc177fd603fac',
 '2bd5116679ab387ec6bdf53eaa26765853e5b18f34043aaab1cab631a204eafa'])],
 ('zeta-objects.tar.zst','https://github.com/josusanmartin/riemann/releases/download/compact-zeta-build-435-01/zeta-objects.tar.zst','762c64a22b084ef00a150b3b7145b153dff320e762eb5a378fc0ba9a8cf5e4fe')]

def download(item):
    name,url,digest=item;target=DL/name
    if target.exists() and hashlib.file_digest(target.open('rb'),'sha256').hexdigest()==digest:
        print('Verified cached',name,flush=True);return
    temp=target.with_suffix(target.suffix+'.part')
    h=hashlib.sha256();size=0
    with urllib.request.urlopen(url,timeout=90) as src,temp.open('wb') as dst:
        while chunk:=src.read(1024*1024):dst.write(chunk);h.update(chunk);size+=len(chunk)
    assert h.hexdigest()==digest,(name,h.hexdigest())
    temp.rename(target);print('Downloaded and verified',name,size,flush=True)

class Chain(io.RawIOBase):
    def __init__(self,paths,consume=False):self.paths=iter(paths);self.file=None;self.consume=consume;self.path=None
    def readable(self):return True
    def readinto(self,b):
        while True:
            if self.file is None:
                try:self.path=next(self.paths);self.file=self.path.open('rb')
                except StopIteration:return 0
            n=self.file.readinto(b)
            if n:return n
            self.file.close();self.file=None
            if self.consume:self.path.unlink()

def extract(paths,dest,strip=False,consume=False):
    dest.mkdir(parents=True,exist_ok=True);count=total=skipped=0
    with zstandard.ZstdDecompressor().stream_reader(io.BufferedReader(Chain(paths,consume))) as stream:
        with tarfile.open(fileobj=stream,mode='r|') as tar:
            for member in tar:
                parts=Path(member.name).parts
                if strip:parts=parts[1:]
                if not parts:continue
                rel=Path(*parts)
                assert not rel.is_absolute() and '..' not in rel.parts
                # Lean 4.35 requires its .olean.server sections during imports.
                # Native static-linking sources are unnecessary here.
                if str(rel).endswith(('.a','.c','.o','.ilean')) or rel.parts[0] in ['src','include','share']:
                    skipped+=member.size;continue
                out=dest/rel
                if member.isdir():out.mkdir(parents=True,exist_ok=True);continue
                if member.issym():
                    out.parent.mkdir(parents=True,exist_ok=True)
                    if not out.exists():out.symlink_to(member.linkname)
                    continue
                if not member.isfile():continue
                out.parent.mkdir(parents=True,exist_ok=True)
                if out.exists() and out.stat().st_size==member.size:
                    count+=1;total+=member.size;continue
                with tar.extractfile(member) as src,out.open('wb') as dst:shutil.copyfileobj(src,dst)
                os.chmod(out,member.mode);count+=1;total+=member.size
    print('Extracted',dest,'files',count,'bytes',total,'skipped',skipped,flush=True)
    return {'files':count,'bytes':total,'skipped':skipped}

def main():
    DL.mkdir(parents=True,exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(download,ASSETS))
    stats={}
    stats['lean']=extract([DL/ASSETS[0][0]],ROOT/'lean',strip=True,consume=True)
    stats['runtime']=extract([DL/x[0] for x in ASSETS[1:4]],ROOT/'runtime',consume=True)
    stats['zeta']=extract([DL/ASSETS[4][0]],ROOT/'runtime/deps/zeta',consume=True)
    (ROOT/'installation.json').write_text(json.dumps(stats,indent=2)+'\n')
    print('Installation complete',flush=True)

if __name__=='__main__':main()
