import os,json,subprocess,time
from pathlib import Path
w=Path(__file__).resolve().parent/'work';j=json.loads((w/'lean_environment.json').read_text());e=os.environ.copy();e['LEAN_PATH']=j['LEAN_PATH'];e['LEAN_NUM_THREADS']='2'
(w/'Trace.lean').write_text('import ChallengeDeps\n#check Nat\n')
with (w/'trace_import.log').open('w') as log:
 p=subprocess.Popen(['strace','-f','-tt','-o',str(w/'trace_syscalls.log'),j['lean'],'-j2','Trace.lean'],env=e,cwd=w,stdout=log,stderr=log)
 try:p.wait(timeout=35)
 except subprocess.TimeoutExpired:p.terminate();p.wait()
print('result',p.returncode,flush=True)
