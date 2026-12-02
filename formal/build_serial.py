"""Resume the complete proof sequentially after the parallel runtime was killed."""
from pathlib import Path
import os,json,subprocess,time,hashlib,sys,resource
W=Path(__file__).resolve().parent/'work';cfg=json.loads((W/'lean_environment.json').read_text());e=os.environ.copy();e['LEAN_PATH']=cfg['LEAN_PATH'];e['LEAN_NUM_THREADS']='1';records=[]
previous={r['module']:r for r in json.loads((W/'build_results.json').read_text())} if (W/'build_results.json').exists() else {}
modules=[f'Base{i:02d}' for i in range(26)]
if (W.parent/'numeric_split_manifest.json').exists():
 modules[10:10]=['NumericRunCommon']+[f'NumericRun{i:02d}' for i in range(11)]
for name in ['ChallengeDeps/CandidateSpec','NoInfoRun']+modules+['SourceTail']:
 src=W/(name+'.lean');obj=W/(name+'.olean');sha=hashlib.sha256(src.read_bytes()).hexdigest()
 prior=previous.get(name,{})
 same=prior.get('source_sha256')==sha
 known_good=same and prior.get('status')==0
 known_failed=same and prior.get('status',0)!=0
 if obj.exists() and (known_good or (not known_failed and obj.stat().st_mtime>src.stat().st_mtime)):
  records.append({'module':name,'cached':True,'status':0,'source_sha256':sha,'cache_basis':'successful matching source hash' if known_good else 'output newer than source'});continue
 print('Compiling sequentially',name,flush=True);start=time.time()
 memory_mb=int(os.environ.get('RH_LEAN_MEMORY_MB',7000 if name in {'NumericRun09','NumericRun10','Base10'} else 6000))
 with (W/(name+'.log')).open('w') as log:
  p=subprocess.run([cfg['lean'],'-j1',f'-M{memory_mb}','--tstack=400000','-DElab.async=false','-DmaxHeartbeats=0','-DmaxRecDepth=100000','-Dlinter.unusedSimpArgs=false','-Dlinter.unusedVariables=false','-o',str(obj),str(src)],cwd=W,env=e,stdout=log,stderr=subprocess.STDOUT)
 r={'module':name,'status':p.returncode,'seconds':round(time.time()-start,2),'source_sha256':sha,'memory_budget_mb':memory_mb,'child_peak_rss_kib_so_far':resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss};records.append(r);print(r,flush=True)
 (W/'build_results.json').write_text(json.dumps(records,indent=2)+'\n')
 if p.returncode:print((W/(name+'.log')).read_text()[-12000:],flush=True);sys.exit(p.returncode)
(W/'build_results.json').write_text(json.dumps(records,indent=2)+'\n')
