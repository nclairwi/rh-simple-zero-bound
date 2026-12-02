"""Build a minimal numerical update of the credited, pinned upstream proof.

Only Gram factors, their computed outputs, the stated bound, and the final
conditional wrappers change. Analytic arguments are inherited unchanged.
"""
from pathlib import Path
import sys,re,pickle,lzma,hashlib,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from decode_certificate import ROOT,SOURCE,CHUNKS,Reader,packet
from expand_source import catalog
sys.set_int_max_str_digits(0)
D=pickle.load(open(ROOT/'formal/polished_certificate.pkl','rb'));rpt=json.loads((ROOT/'formal/polished_exact.json').read_text());assert rpt['meets_target']
src=SOURCE.read_text();original=packet(src,'tables');r=Reader(original)
m,n,qo,od=[r.u() for _ in range(4)]
for i in range(m):
 for j in range(i,m):r.ent()
for i in range(n):
 dm,de,nz=r.u(),r.u(),r.u()
 for j in range(nz):r.u();r.ent()
for i in range(n):r.u();r.u();r.u()
nf=r.u();prefix=original[:r.p]
for i in range(nf):
 w,nr=r.u(),r.u()
 for j in range(nr):r.z()
suffix=original[r.p:]
def u(n):
 out=bytearray()
 while n>=128:out.append(n%128+128);n//=128
 out.append(n);return bytes(out)
def z(n):return u(2*n if n>=0 else -2*n-1)
rows=bytearray()
for f in D['factors']:
 nf=len(f)
 while nf and f[nf-1]==0:nf-=1
 rows+=u(len(f))+u(nf)+b''.join(z(v) for v in f[:nf])
tables=prefix+rows+suffix
chunks=[]
for i in range(26):
 s=(CHUNKS/f'knausgard-chunk-{i:02d}.lean').read_text()
 if i==0:
  assert s.count('Int.mul 8573 ')==1 and s.count('Int.mul 10000 ')==1
  s=s.replace('Int.mul 8573 ','Int.mul 8573044 ').replace('Int.mul 10000 ','Int.mul 10000000 ')
 if i==18:
  a=s.index('section Src_Distinct67_WPF_SoundFinal');b=s.index('end Src_Distinct67_WPF_SoundFinal',a)+len('end Src_Distinct67_WPF_SoundFinal')
  section=re.sub(r'\b8573\b','8573044',s[a:b]);section=re.sub(r'\b10000\b','10000000',section);s=s[:a]+section+s[b:]
 if i in (19,25):s=s.replace('8573 / 10000','8573044 / 10000000')
 chunks.append(s)

def fnv(b):
 h=2166136261
 for x in b:h=((h^x)*16777619)&0xffffffff
 return h
alphabet=''.join(chr(i) for i in range(32,127) if i not in (34,92))
def packed_command(name,b):
 raw=lzma.compress(b,format=lzma.FORMAT_RAW,filters=[dict(id=lzma.FILTER_LZMA1,dict_size=1<<26,lc=3,lp=0,pb=2)])
 raw+=bytes((-len(raw))%13);out=[]
 for k in range(0,len(raw),13):
  v=int.from_bytes(raw[k:k+13],'little');digits=[]
  for _ in range(16):v,d=divmod(v,93);digits.append(alphabet[d])
  assert v==0;out.append(''.join(reversed(digits)))
 s=''.join(out);return f'#board_{name} {len(b)} {fnv(b)}\n'+''.join('  "'+s[k:k+4096]+'"\n' for k in range(0,len(s),4096))
for name,b in [('tables',tables),('text',chr(30).join(chunks).encode())]:
 pattern=r'^#board_'+name+r' (\d+) (\d+)\s*((?:"[^"\n]*"\s*)+)'
 src,count=re.subn(pattern,lambda _:packed_command(name,b),src,flags=re.M);assert count==1
src=src.replace('let digit : Int := z*64+2^33','let digit : Int := z+2^33')
src=src.replace('-- Entries on the 26-bit grid are carried as integers on the checker\'s 32-bit grid.','-- Updated Gram factors are stored directly on the checker\'s 32-bit grid.')
cat=catalog(D);work=ROOT/'formal/work';header=src[:src.index('/- A formal proof')];manifest=[]
if '--compact-only' not in sys.argv:
 for marker in ['numeric_split_manifest.json','numeric_core_imports.json','noinfo_manifest.json','section_loader_manifest.json','transport_module_adaptation.json','source_change_audit.json']:
  (ROOT/'formal'/marker).unlink(missing_ok=True)
for i,s in enumerate(chunks):
 expanded=re.sub('§([0-9]+)§',lambda m:cat[int(m[1])],s);b=expanded.encode();hh=fnv(b)
 src,count=re.subn(r'^#board_run '+str(i)+r' \d+ \d+',f'#board_run {i} {len(b)} {hh}',src,flags=re.M);assert count==1
 if '--compact-only' not in sys.argv:(work/f'Base{i:02d}.lean').write_text((header if i==0 else f'import Base{i-1:02d}\n')+expanded)
 manifest.append({'chunk':i,'bytes':len(b),'fnv1a32':hh,'sha256':hashlib.sha256(b).hexdigest()})
# Expose a fully explicit RH hypothesis for the new theorem.
a=src.index('theorem candidate_critical_line_bound :');b=src.index('\nend\n\n#print axioms',a)
old=src[a:b]
conditional=old.replace('theorem candidate_critical_line_bound :','theorem conditional_simple_bound (hRH : RiemannHypothesis) :').replace('theorem candidate_critical_line_bound_cumulative :','theorem conditional_simple_bound_cumulative (hRH : RiemannHypothesis) :').replace('_root_.riemannHypothesis','hRH')
wrappers='''\ntheorem candidate_critical_line_bound := conditional_simple_bound _root_.riemannHypothesis\ntheorem candidate_critical_line_bound_cumulative := conditional_simple_bound_cumulative _root_.riemannHypothesis\n'''
src=src[:a]+conditional+wrappers+src[b:]

credit='''/- Numerical certificate refinement by Nik Clair-Williams with OpenAI Codex, 2026-11-29.
This derivative preserves Kristian Muri Knausgård's analytic proof and license.
Pinned upstream: cf8b7c25f199e3f535a0d823c0fdbc012420b0fd.
This derivative targets 71.46088% (893261/1250000).
Only the Gram data and rational target are strengthened. Full verification
status is recorded separately; source generation alone is not verification. -/\n'''
src=src.replace('section\nopen Lean Elab Command',credit+'\nsection\nopen Lean Elab Command',1)
# Machine-check that our compressor is the inverse of the audited decoder.
assert packet(src,'tables')==tables and packet(src,'text')==chr(30).join(chunks).encode()
(ROOT/'formal/Candidate.lean').write_text(src)
(work/'Candidate.lean').write_text(src)
tail=src[src.index('section Src_SimpleTrack'):]
tail=tail.replace(wrappers,'').replace('#print axioms candidate_critical_line_bound_cumulative','#print axioms conditional_simple_bound_cumulative').replace('#print axioms candidate_critical_line_bound','#print axioms conditional_simple_bound')
(work/'SourceTail.lean').write_text('import Base25\n'+tail)
(ROOT/'formal/candidate_source_manifest.json').write_text(json.dumps({'source_sha256':hashlib.sha256(src.encode()).hexdigest(),'source_bytes':len(src.encode()),'upstream_sha256':D['source_sha256'],'chunks':manifest,'target':'893261/1250000'},indent=2)+'\n')
print('Candidate source',len(src.encode()),hashlib.sha256(src.encode()).hexdigest(),flush=True)
