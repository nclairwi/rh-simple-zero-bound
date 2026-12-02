"""Compile expanded pinned proof modules with the actual RH foundation cache."""
from pathlib import Path
import json,subprocess,os,time,sys
W=Path(__file__).resolve().parent/'work';config=json.loads((W/'lean_environment.json').read_text());e=os.environ.copy();e['LEAN_PATH']=config['LEAN_PATH'];e['LEAN_NUM_THREADS']='2'
mods=['ChallengeDeps/CandidateSpec']+[f'Base{i:02d}' for i in range(26)]
for name in mods:
 out=W/(name+'.olean');src=W/(name+'.lean');log=W/(name.replace('/','_')+'.log')
 if out.exists() and out.stat().st_mtime>src.stat().st_mtime:print('Cached',name,flush=True);continue
 start=time.time();print('Compiling',name,flush=True)
 with log.open('w') as f:
  r=subprocess.run([config['lean'],'-j2','--tstack=400000','-DmaxHeartbeats=0','-DmaxRecDepth=100000','-o',str(out),str(src)],cwd=W,env=e,stdout=f,stderr=subprocess.STDOUT)
 print('Finished',name,'status',r.returncode,'seconds',round(time.time()-start,2),flush=True)
 if r.returncode:print(log.read_text()[:12000],flush=True);sys.exit(r.returncode)
