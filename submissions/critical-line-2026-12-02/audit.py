from pathlib import Path
from fractions import Fraction
import hashlib,json,re
P=Path(__file__).resolve().parent
def mask(s):
 out=list(s);i=depth=0
 while i<len(s):
  if depth:
   if s.startswith('/-',i):depth+=1;out[i:i+2]='  ';i+=2
   elif s.startswith('-/',i):depth-=1;out[i:i+2]='  ';i+=2
   else:
    if s[i]!='\n':out[i]=' '
    i+=1
  elif s.startswith('/-',i):depth=1;out[i:i+2]='  ';i+=2
  elif s.startswith('--',i):
   while i<len(s) and s[i]!='\n':out[i]=' ';i+=1
  elif s[i]=='"':
   out[i]=' ';i+=1
   while i<len(s):
    c=s[i];out[i]=' ';i+=1
    if c=='\\' and i<len(s):out[i]=' ';i+=1
    elif c=='"':break
  else:i+=1
 assert depth==0
 return ''.join(out)
def main():
 source=(P/'Solution.lean').read_text();decoded=(P/'source.restored').read_text()
 forbidden=re.compile(r'\b(?:sorry|admit|axiom|sorryAx|Float|native_decide|implemented_by)\b')
 for label,raw in [('submission',source),('expanded mathematics',decoded)]:
  text=mask(raw);assert not forbidden.search(text),label
  assert not re.search(r'(?m)^\s*(?:noncomputable\s+)?(?:def|abbrev|opaque|axiom)\s+(?:_root_\.)?(?:Zeta23\.)?(?:Ncount|Nsimple|N0star|RiemannHypothesis)\b',text),label
 hits=[]
 for path in (P.parent/'rh-simple-zero-bound').rglob('*.lean'):
  for n,line in enumerate(mask(path.read_text()).splitlines(),1):
   if forbidden.search(line):hits.append({'path':str(path.relative_to(P.parent/'rh-simple-zero-bound')),'line':n,'tokens':forbidden.findall(line)})
 assert all(x['path']=='formal/work/StatementReference.lean' for x in hits)
 starter=(P/'Solution.starter.lean').read_text();names=['candidate_strict_improvement','candidate_critical_line_bound','candidate_critical_line_bound_cumulative']
 for name in names:
  pattern=r'theorem '+name+r'\s*:(.*?)\s*:= by'
  a=re.search(pattern,source,re.S);b=re.search(pattern,starter,re.S)
  assert a and b and re.sub(r'\s+','',a[1])==re.sub(r'\s+','',b[1])
 assert 'Zeta23.N0star' in decoded and 'Zeta23.Ncount' in decoded
 record=json.loads((P/'critical-line-record.json').read_text())['exactRational']
 incumbent=Fraction(int(record['numerator']),int(record['denominator']));candidate=Fraction(8573168,10000000)
 finite=Fraction(json.loads((P.parent/'rh-simple-zero-bound/formal/polished_exact.json').read_text())['distinct_exact'])
 assert incumbent<candidate<finite
 audit={'source_sha256':hashlib.sha256(source.encode()).hexdigest(),'source_bytes':len(source.encode()),'exact_starter_signatures':names,'forbidden_submission_tokens':[],'replacement_count_or_RH_definitions':[],'archival_reference_only_hits_excluded_from_submission':hits,'candidate':str(candidate),'incumbent':str(incumbent),'exact_improvement':str(candidate-incumbent),'independent_verifier':'not yet submitted'}
 (P/'submission-audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit,indent=2))
if __name__=='__main__':main()
