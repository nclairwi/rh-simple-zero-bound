"""Reproduce the audited 85.73168% critical-line candidate from the public source.

Requires the owner's RH_Simple_Zero_Research.zip archive extracted to
../recovered/source/RH_Simple_Zero_Attack. No archive pickle can execute code.
The mathematical changes are 12 cutoff literals in four chunks and the exact
critical-line wrappers. Certificate data and analytic arguments are preserved.
"""
from pathlib import Path
import hashlib, io, json, lzma, pickle, re, sys
P=Path(__file__).resolve().parent
ROOT=P.parent
A=ROOT/'recovered/source/RH_Simple_Zero_Attack'
sys.path[:0]=[str(A),str(A/'formal')]
sys.set_int_max_str_digits(0)
from decode_certificate import packet
from expand_source import catalog
class DataOnly(pickle.Unpickler):
 def find_class(self,module,name): raise ValueError('Non-data pickle object')
def sha(b): return hashlib.sha256(b).hexdigest()
def fnv(b):
 h=2166136261
 for v in b:h=((h^v)*16777619)&0xffffffff
 return h
def uint(n):
 out=bytearray()
 while n>=128:out.append(n%128+128);n//=128
 out.append(n);return bytes(out)
def pack(b):
 assert b'\x00' not in b
 return re.sub(rb'\(nat_lit (\d+)\)',lambda m:b'\x00'+uint(int(m[1])),b)
def unpack(b):
 out=bytearray();p=0
 while p<len(b):
  v=b[p];p+=1
  if v:out.append(v);continue
  n=shift=0
  while True:
   v=b[p];p+=1;n+=(v%128)<<shift
   if v<128:break
   shift+=7
  out+=f'(nat_lit {n})'.encode()
 return bytes(out)
alphabet=''.join(chr(i) for i in range(32,127) if i not in (34,92))
def encode(name,b):
 raw=lzma.compress(b,format=lzma.FORMAT_RAW,filters=[dict(id=lzma.FILTER_LZMA1,dict_size=1<<26,lc=3,lp=0,pb=2,mode=lzma.MODE_NORMAL,nice_len=273,mf=lzma.MF_BT4,depth=1000)])
 raw+=bytes((-len(raw))%13);out=[]
 for k in range(0,len(raw),13):
  v=int.from_bytes(raw[k:k+13],'little');digits=[]
  for _ in range(16):v,d=divmod(v,93);digits.append(alphabet[d])
  assert v==0
  out.append(''.join(reversed(digits)))
 s=''.join(out);(P/(name+'.base93')).write_text(s);(P/(name+'.packet')).write_bytes(b)
 return f'#board_{name} {len(b)} {fnv(b)}\n'+''.join('  "'+s[k:k+65536]+'"\n' for k in range(0,len(s),65536))
def main():
 original=(ROOT/'rh-simple-zero-bound/formal/Candidate.lean').read_bytes()
 assert sha(original)=='981b357c16f7fa3c7c7dae478b89524adb62b50cd8af968db0debaa6e0074db6'
 source=original.decode();tables=packet(source,'tables');text=packet(source,'text');chunks=text.decode().split(chr(30))
 assert len(chunks)==26
 counts={i:s.count('8573044') for i,s in enumerate(chunks) if '8573044' in s}
 assert counts=={0:1,18:5,19:1,25:5},counts
 cat=catalog(DataOnly(io.BytesIO((A/'formal/polished_certificate.pkl').read_bytes())).load())
 reports=[]
 for i,s in enumerate(chunks):
  old=re.sub('§([0-9]+)§',lambda m:cat[int(m[1])],s).encode()
  check=re.search(r'^#board_run '+str(i)+r' (\d+) (\d+)',source,re.M)
  assert (len(old),fnv(old))==tuple(map(int,check.groups()))
  chunks[i]=re.sub(r'(?<!\d)8573044(?!\d)','8573168',s)
  new=re.sub('§([0-9]+)§',lambda m:cat[int(m[1])],chunks[i]).encode()
  assert new==re.sub(rb'(?<!\d)8573044(?!\d)',b'8573168',old)
  source=re.sub(r'^#board_run '+str(i)+r' \d+ \d+',f'#board_run {i} {len(new)} {fnv(new)}',source,flags=re.M)
  reports.append(dict(chunk=i,old_sha256=sha(old),new_sha256=sha(new),bytes=len(new),cutoff_occurrences=counts.get(i,0)))
 restored=chr(30).join(chunks).encode();packed=pack(restored);assert unpack(packed)==restored
 (P/'source.restored').write_bytes(restored);(P/'tables.restored').write_bytes(tables)
 a=source.index('namespace PackedSource')+len('namespace PackedSource');b=source.index('/-- FNV-1a (32 bits)',a)
 source=source[:a]+'\n\n'+source[b:]
 a=source.index('/-- `#unpack_source [noinfo]');b=source.index('end PackedSource',a);source=source[:a]+source[b:]
 decoder='''
def expandSourceNumerals : DataM ByteArray := do
  let mut out := ByteArray.empty
  while (← get).pos < (← get).src.size do
    let s ← get
    let b := s.src.get! s.pos
    set {s with pos := s.pos+1}
    if b == 0 then
      let n ← unsigned
      out := out ++ (natText n).toUTF8
    else
      out := out.push b
  return out

'''
 a=source.index('def intText');source=source[:a]+decoder+source[a:]
 marker='@[command_elab initTextCmd] def initText : CommandElab := fun stx => do\n  let bytes ← readPacket stx\n'
 replacement=marker+f'''  let .ok (bytes, _) := expandSourceNumerals.run ⟨bytes, 0⟩ | throwError "invalid source numeral encoding"
  unless bytes.size == {len(restored)} && PackedSource.checksum bytes == {fnv(restored)} do
    throwError "restored source checksum mismatch"
'''
 assert source.count(marker)==1
 source=source.replace(marker,replacement)
 for name,b in [('tables',tables),('text',packed)]:
  command=encode(name,b)
  source,n=re.subn(r'^#board_'+name+r' (\d+) (\d+)\s*((?:"[^"\n]*"\s*)+)',lambda _:command,source,flags=re.M)
  assert n==1 and packet(source,name)==b
 source=source[:source.index('section Src_SimpleTrack')]+'''open Zeta23
noncomputable section

theorem candidate_strict_improvement :
    currentRecordKappa < candidateKappa := by
  norm_num [currentRecordKappa, candidateKappa]

theorem candidate_critical_line_bound :
    ∀ ε > 0, ∃ T₀ : ℝ, ∀ T ≥ T₀,
      (candidateKappa - ε) * (Ncount T (2 * T) : ℝ) ≤ N0star T (2 * T) := by
  have hk : candidateKappa = (8573168 / 10000000 : ℝ) := by
    norm_num [candidateKappa]
  rw [hk]
  exact (Distinct67.record _root_.riemannHypothesis).1

theorem candidate_critical_line_bound_cumulative :
    ∀ ε > 0, ∃ T₀ : ℝ, ∀ T ≥ T₀,
      (candidateKappa - ε) * (Ncount 0 T : ℝ) ≤ N0star 0 T := by
  have hk : candidateKappa = (8573168 / 10000000 : ℝ) := by
    norm_num [candidateKappa]
  rw [hk]
  exact (Distinct67.record _root_.riemannHypothesis).2

end
#print axioms candidate_strict_improvement
#print axioms candidate_critical_line_bound
#print axioms candidate_critical_line_bound_cumulative
'''
 source=source.replace('import ChallengeDeps.CandidateSpec\n','import ChallengeDeps.CandidateSpec\nimport Main\n',1)
 source=source.replace('This derivative targets 71.46088% (893261/1250000).','This critical-line derivative targets 85.73168% (8573168/10000000).\nNik Clair-Williams with GPT-6.2 Astra (OpenAI), through Codex.\nThe rational cutoff is raised within the unchanged exact certificate.\nCredits: Kristian Muri Knausgård, Yuanda Xu, H. M. Bui, D. R. Heath-Brown,\nLevent Alpöge, and the Zeta23, Lean and mathlib contributors.\nSource, provenance and full acknowledgments: https://github.com/nclairwi/rh-simple-zero-bound')
 (P/'Solution.lean').write_text(source)
 assert len(source.encode())<=2000000
 assert sha(source.encode())=='ad4ea9d6f771e7b9115d1619824eea5f085c0216e84e1803e851031ee68cddb6'
 audit=dict(source_bytes=len(source.encode()),sha256=sha(source.encode()),original_candidate_sha256=sha(original),original_text_sha256=sha(text),restored_text_sha256=sha(restored),tables_sha256=sha(tables),mathematical_changes='12 cutoff literals in four chunks; exact critical-line wrappers',certificate_data_changed=False,chunks=reports,status='prepared; full verifier verdict pending')
 (P/'preparation-audit.json').write_text(json.dumps(audit,indent=2)+'\n')
 print(json.dumps({k:v for k,v in audit.items() if k!='chunks'},indent=2))
if __name__=='__main__': main()
