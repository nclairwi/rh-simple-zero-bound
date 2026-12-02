"""Compile independent integer tables with only Lean's core imports."""
from pathlib import Path
import json,os,subprocess,time,hashlib,sys
W=Path(__file__).resolve().parent/'work';cfg=json.loads((W/'lean_environment.json').read_text());e=os.environ.copy();e['LEAN_PATH']=cfg['LEAN_PATH'];e['LEAN_NUM_THREADS']='1';records=[]
for i in [21,23,24]:
 name=f'Base{i:02d}';p=W/(name+'.lean');print('Compiling',name,flush=True);start=time.time()
 with (W/(name+'.log')).open('w') as f:r=subprocess.run([cfg['lean'],'-j1','--tstack=400000','-DmaxHeartbeats=0','-DmaxRecDepth=100000','-o',name+'.olean',name+'.lean'],cwd=W,env=e,stdout=f,stderr=subprocess.STDOUT)
 record={'module':name,'status':r.returncode,'seconds':round(time.time()-start,2),'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest()};records.append(record);print(record,flush=True)
 (W/'data_build_results.json').write_text(json.dumps(records,indent=2)+'\n')
 if r.returncode:print((W/(name+'.log')).read_text()[-5000:],flush=True);sys.exit(r.returncode)
