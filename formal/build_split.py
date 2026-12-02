"""Build proof modules with bounded parallelism and explicit RH conclusions.

The numerical and analytic prerequisites are independent until module 18.
Private helper declarations are made public in this modular build, because
upstream's monolithic source legitimately uses them across chunk boundaries.
Their types and proof bodies are unchanged.
"""
from pathlib import Path
import subprocess,json,os,time,concurrent.futures,re,hashlib,sys
W=Path(__file__).resolve().parent/'work';config=json.loads((W/'lean_environment.json').read_text());e=os.environ.copy();e['LEAN_PATH']=config['LEAN_PATH'];e['LEAN_NUM_THREADS']='2'
for i in range(11,26):
 p=W/f'Base{i:02d}.lean';s=p.read_text();s=re.sub(r'(?m)^private (lemma|theorem|def|abbrev) ',r'\1 ',s)
 if i==11:s=s.replace('import Base10\n','import Base00\n',1)
 if i==18 and 'import Base10\n' not in s:s=s.replace('import Base17\n','import Base17\nimport Base10\n',1)
 if i in (21,23,24):s=re.sub(r'^import Base[0-9]+\n','import Lean\n',s,count=1)
 if i==22 and 'import Base20\n' not in s:s=s.replace('import Base21\n','import Base20\nimport Base21\n',1)
 if i==25 and 'import Base22\n' not in s:s=s.replace('import Base24\n','import Base22\nimport Base23\nimport Base24\n',1)
 if i >= 14 and 'PROOF_STAGE' not in s:
  s=re.sub(r'(?m)^(section (Src_\w+))\s*$',lambda m:m[1]+'\n\n#eval IO.println \"PROOF_STAGE '+m[2]+'\"',s)
 if p.read_text()!=s:p.write_text(s)

def compile(name):
 out=W/(name+'.olean');src=W/(name+'.lean');log=W/(name+'.log')
 if out.exists() and out.stat().st_mtime>src.stat().st_mtime:return {'module':name,'cached':True,'status':0}
 start=time.time();print('Compiling',name,flush=True)
 with log.open('w') as f:r=subprocess.run([config['lean'],'-j2','--tstack=400000','-DmaxHeartbeats=0','-DmaxRecDepth=100000','-Dlinter.unusedSimpArgs=false','-Dlinter.unusedVariables=false','-o',str(out),str(src)],env=e,cwd=W,stdout=f,stderr=subprocess.STDOUT)
 record={'module':name,'status':r.returncode,'seconds':round(time.time()-start,2),'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest()};print(record,flush=True)
 if r.returncode:print(log.read_text()[-10000:],flush=True)
 return record

def chain(indices):
 out=[]
 for i in indices:
  r=compile(f'Base{i:02d}');out.append(r)
  if r['status']:break
 return out
spec_result=compile("ChallengeDeps/CandidateSpec")
records=[spec_result]
if spec_result["status"]:sys.exit(spec_result["status"])
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
 a=pool.submit(chain,range(11));b=pool.submit(chain,range(11,18));records.extend(a.result());records.extend(b.result())
if all(r['status']==0 for r in records):
 records.extend(chain(range(18,26)))
 if all(r['status']==0 for r in records):records.append(compile('SourceTail'))
(W/'build_results.json').write_text(json.dumps(records,indent=2)+'\n')
sys.exit(0 if all(r['status']==0 for r in records) else 1)
