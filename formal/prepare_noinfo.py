"""Adapt canonical modules for bounded-memory compilation without editor trees."""
from pathlib import Path
import re,json,hashlib
P=Path(__file__).resolve().parent;W=P/'work';manifest=[]
def fnv(b):
 h=2166136261
 for x in b:h=((h^x)*16777619)&0xffffffff
 return h
for i in range(26):
 p=W/f'Base{i:02d}.lean';s=p.read_text()
 if '#run_noinfo ' in s:
  body=W/f'Base{i:02d}Body.lean';manifest.append({'module':p.stem,'body_sha256':hashlib.sha256(body.read_bytes()).hexdigest()});continue
 if i>=11:
  s=re.sub(r'(?m)^private (lemma|theorem|def|abbrev) ',r'\1 ',s)
  if i==11:s=s.replace('import Base10\n','import Base00\n',1)
  if i==18 and 'import Base10\n' not in s:s=s.replace('import Base17\n','import Base17\nimport Base10\n',1)
  if i in (21,23,24):s=re.sub(r'^import Base[0-9]+\n','import Lean\n',s,count=1)
  if i==22 and 'import Base20\n' not in s:s=s.replace('import Base21\n','import Base20\nimport Base21\n',1)
  if i==25 and 'import Base22\n' not in s:s=s.replace('import Base24\n','import Base22\nimport Base23\nimport Base24\n',1)
  if i>=14 and 'PROOF_STAGE' not in s:s=re.sub(r'(?m)^(section (Src_\w+))\s*$',lambda m:m[1]+'\n\n#eval IO.println "PROOF_STAGE '+m[2]+'"',s)
 if p.read_text()!=s:p.write_text(s)
 obj=p.with_suffix('.olean')
 if obj.exists() and obj.stat().st_mtime>p.stat().st_mtime:continue
 if i<10:continue
 lines=s.splitlines(keepends=True);k=0
 while k<len(lines) and lines[k].startswith('import '):k+=1
 header=''.join(lines[:k]);body=''.join(lines[k:]);name=f'Base{i:02d}Body.lean';b=body.encode();(W/name).write_text(body)
 p.write_text(header+'import NoInfoRun\n'+f'#run_noinfo "{name}" {len(b)} {fnv(b)}\n')
 manifest.append({'module':p.stem,'body_sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'fnv1a32':fnv(b)})
(P/'noinfo_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print('Prepared',len(manifest),'bounded-memory modules')
