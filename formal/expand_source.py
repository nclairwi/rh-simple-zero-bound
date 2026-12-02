"""Expand the pinned source into ordinary Lean modules, checking every chunk hash."""
from pathlib import Path
import sys,re,pickle,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from decode_certificate import ROOT,SOURCE,CHUNKS,Reader,packet
sys.set_int_max_str_digits(0)
def nt(n):return f'(nat_lit {n})'
def it(n):return f'(Int.ofNat {nt(n)})' if n>=0 else f'(Int.negSucc {nt(-n-1)})'
def pt(p):return '('+it(p[0])+','+nt(p[1])+')'
def ar(x):return '['+','.join(x)+']'
def norm(n):
 if n==0:return 0,0
 e=(abs(n)&-abs(n)).bit_length()-1;return n>>e,e

def catalog(data):
 r=Reader(packet(SOURCE.read_text(),'tables'));m,n,qo,od=[r.u() for _ in range(4)]
 def ep():return r.z(),r.u()
 upper=[[ep() for j in range(i,m)] for i in range(m)]
 full=[[upper[j][i-j] if j<i else upper[i][j-i] for j in range(m)] for i in range(m)]
 low=ar(ar(pt(full[i][j]) for j in range(i)) for i in range(m))
 val=[[z<<e for z,e in row] for row in full]
 rows=[];dens=[];cv=[]
 for _ in range(n):
  dm,de,nz=r.u(),r.u(),r.u();row=[];txt=[pt((0,0))]*m
  for _ in range(nz):
   k=r.u();p=ep();row.append((k,p[0]<<p[1]));txt[k]=pt(p)
  rows.append(row);dens.append(dm<<de);cv.append('('+ar(txt)+','+nt(dm)+','+nt(de)+')')
 rt=[];ct=[]
 for i in range(n):
  code,bound,exp=r.u(),r.u(),r.u()
  rv=[sum(d*val[y][z] for y,d in rows[i]) for z in range(m)]
  rt.append(ar(pt(norm(v)) for v in rv))
  ct.append('⟨'+nt(code)+','+nt(bound)+','+nt(exp)+','+ar(pt(norm(v)) for v in data['O'][i][i:])+'⟩')
 out=[ar(ar(pt(p) for p in row) for row in upper),ar(cv),low,ar(rt),ar(ct)]
 for width,fw,rev,ds in data['packed']:
  mask=(1<<8192)-1;s=nt(fw&mask);fw>>=8192;shift=8192
  while fw:
   v=fw&mask
   if v:s='(Nat.lor '+s+' (Nat.shiftLeft '+nt(v)+' '+nt(shift)+'))'
   fw>>=8192;shift+=8192
  out.append(s)
 for block in data['outputs']:out.append(ar('('+nt(k)+','+nt(v+(1<<1200))+')' for k,v in block.items()))
 assert len(out)==1444
 return out

def main():
 data=pickle.load(open(ROOT/'decoded_certificate.pkl','rb'));cat=catalog(data);src=SOURCE.read_text()
 work=ROOT/'formal/work';work.mkdir(exist_ok=True)
 header=src[:src.index('/- A formal proof')]
 report=[]
 for i in range(26):
  s=(CHUNKS/f'knausgard-chunk-{i:02d}.lean').read_text()
  expanded=re.sub('§([0-9]+)§',lambda m:cat[int(m[1])],s);b=expanded.encode();h=2166136261
  for x in b:h=((h^x)*16777619)&0xffffffff
  exp=re.search(r'^#board_run '+str(i)+r' (\d+) (\d+)',src,re.M)
  assert(len(b),h)==tuple(map(int,exp.groups())),(i,len(b),h,exp.groups())
  prefix=header if i==0 else f'import Base{i-1:02d}\n'
  # All chunks close their namespaces and sections. Lexical options are explicit.
  (work/f'Base{i:02d}.lean').write_text(prefix+expanded)
  report.append(dict(chunk=i,bytes=len(b),fnv=h));print('Exact expansion verified',i,len(b),flush=True)
 (work/'expansion_integrity.json').write_text(json.dumps(report,indent=2)+'\n')
 (work/'SourceTail.lean').write_text('import Base25\n'+src[src.index('section Src_SimpleTrack'):])
if __name__=='__main__':main()
