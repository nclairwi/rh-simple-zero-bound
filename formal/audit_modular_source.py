"""Check that modular proof files differ only by documented build adaptations."""
from pathlib import Path
import sys,pickle,re,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from decode_certificate import ROOT,packet
from expand_source import catalog
D=pickle.load(open(ROOT/'formal/polished_certificate.pkl','rb'));cat=catalog(D);src=(ROOT/'formal/Candidate.lean').read_text();chunks=packet(src,'text').decode().split(chr(30));header=src[:src.index('/- A formal proof')];rows=[]
for i,ch in enumerate(chunks):
 s=re.sub('§([0-9]+)§',lambda m:cat[int(m[1])],ch)
 if i>=11:s=re.sub(r'(?m)^private (lemma|theorem|def|abbrev) ',r'\1 ',s)
 if i>=14:s=re.sub(r'(?m)^(section (Src_\w+))\s*$',lambda m:m[1]+'\n\n#eval IO.println "PROOF_STAGE '+m[2]+'"',s)
 if i==17 and (ROOT/'formal/transport_module_adaptation.json').exists():
  old='m.getRoot == `BHB || (`Distinct67.WPC).isPrefixOf m || m == `Solution.Candidate'
  new=old+' ||\n      (['+', '.join(f'`Base{j:02d}' for j in range(26))+'].contains m)'
  assert s.count(old)==1
  s=s.replace(old,new)
 prefix=header if i==0 else ('import Base00\n' if i==11 else 'import Base17\nimport Base10\n' if i==18 else f'import Base{i-1:02d}\n')
 if i in (21,23,24):prefix='import Lean\n'
 if i==22:prefix='import Base20\nimport Base21\n'
 if i==25:prefix='import Base22\nimport Base23\nimport Base24\n'
 if (ROOT/'formal/numeric_core_imports.json').exists():
  if i==0:prefix='import Lean\n'
  if i==11:prefix=header+'import Base00\n'
 expected=prefix+s;p=ROOT/f'formal/work/Base{i:02d}.lean';actual=p.read_text();wrapper_sha=hashlib.sha256(actual.encode()).hexdigest()
 if i==10 and (ROOT/'formal/numeric_split_manifest.json').exists():
  lines=s.splitlines(keepends=True)
  cases=[('NumericRunCommon',['Base09'],'namespace Distinct67.WPF\n'+lines[17]+'end Distinct67.WPF\n')]
  for j in range(11):
   cases.append((f'NumericRun{j:02d}',['NumericRunCommon'],'namespace Distinct67.WPF\nnamespace D\n'+lines[5+j]+'end D\n'+lines[19+2*j]+'end Distinct67.WPF\n'))
  cases.append(('Base10',[f'NumericRun{j:02d}' for j in range(11)],'namespace Distinct67.WPF\n'+''.join(lines[41:-2])+'end Distinct67.WPF\n'))
  split_rows=[]
  for name,imports,expected_body in cases:
   wp=p.parent/(name+'.lean');wr=wp.read_text();m=re.fullmatch(''.join(f'import {im}\n' for im in imports)+r'import NoInfoRun\n#run_noinfo "([^"]+)" (\d+) (\d+)\n',wr);assert m, name
   body=(p.parent/m[1]).read_text();assert body==expected_body,('changed numeric proof',name)
   b=body.encode();h=2166136261
   for x in b:h=((h^x)*16777619)&0xffffffff
   assert (len(b),h)==(int(m[2]),int(m[3]))
   split_rows.append({'module':name,'body_sha256':hashlib.sha256(b).hexdigest()})
  rows.append({'module':'Base10','expanded_sha256':hashlib.sha256(expected.encode()).hexdigest(),'numeric_submodules':split_rows})
  continue
 if '#run_noinfo ' in actual:
  matches=list(re.finditer(r'#run_noinfo \"([^\"]+)\" (\d+) (\d+)\n',actual));assert matches
  assert ''.join(m[0] for m in matches)==actual[actual.index('#run_noinfo '):]
  bodies=[]
  for m in matches:
   body=(p.parent/m[1]).read_text();b=body.encode();h=2166136261
   for x in b:h=((h^x)*16777619)&0xffffffff
   assert (len(b),h)==(int(m[2]),int(m[3]))
   bodies.append(body)
  actual=actual[:actual.index('import NoInfoRun\n')]+''.join(bodies)
 assert actual==expected,('unexpected proof-source edit',i)
 rows.append({'module':f'Base{i:02d}','expanded_sha256':hashlib.sha256(actual.encode()).hexdigest(),'compiled_wrapper_sha256':wrapper_sha})
r={'all_modules_match_canonical_proof':True,'adaptations':['module imports','private helper visibility','diagnostic section messages in modules 14–25','checked no-editor-info source loader','separate numerical declarations when split manifest is present','transport source-module filter recognizes the split Base00--Base25 modules'],'modules':rows}
(ROOT/'formal/source_change_audit.json').write_text(json.dumps(r,indent=2)+'\n');print('All 26 modules match the canonical proof after documented build-only adaptations')
