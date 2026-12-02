from pathlib import Path
import subprocess,os,json,time
w=Path(__file__).resolve().parent/'work';j=json.loads((w/'lean_environment.json').read_text());e=os.environ.copy();e['LEAN_PATH']=j['LEAN_PATH'];e['LEAN_NUM_THREADS']='2'
(w/'Monitor.lean').write_text('import Main\n#check Nat\n')
with (w/'monitor_output.log').open('w') as f:
 p=subprocess.Popen([j['lean'],'-j2','Monitor.lean'],cwd=w,env=e,stdout=f,stderr=f)
 for i in range(6):
  try:p.wait(timeout=10);print('EXIT',p.returncode,flush=True);break
  except subprocess.TimeoutExpired:
   print('TICK',i,flush=True)
   for filename in ['stat','wchan','status']:
    text=(Path('/proc')/str(p.pid)/filename).read_text();print(filename,text if filename!='status' else '\n'.join(x for x in text.splitlines() if x.startswith(('Vm','State','Threads'))),flush=True)
 else:p.terminate();p.wait()
print((w/'monitor_output.log').read_text(),flush=True)
