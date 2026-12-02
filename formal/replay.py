"""Replay the exact RH-conditional conclusions with two independent kernels."""
from pathlib import Path
import subprocess,os,json,time,hashlib,sys,re,resource
W=Path(__file__).resolve().parent/'work';R=W.parent;cfg=json.loads((W/'lean_environment.json').read_text());prefix=Path(cfg['lean']).parent;e=os.environ.copy();e['PATH']=str(prefix)+':'+e['PATH'];e['LEAN_PATH']=cfg['LEAN_PATH'];e['LEAN_NUM_THREADS']='1';e['LEAN_ABORT_ON_PANIC']='1'
stack_hard=resource.getrlimit(resource.RLIMIT_STACK)[1]
resource.setrlimit(resource.RLIMIT_STACK,(stack_hard,stack_hard))
assert (W/'SourceTail.olean').exists(),'Full conditional proof must compile first'
build_records=json.loads((W/'build_results.json').read_text())
assert build_records[-1]['module']=='SourceTail' and all(r['status']==0 for r in build_records),build_records[-1]
for r in build_records:
 source=W/(r['module']+'.lean')
 assert hashlib.file_digest(source.open('rb'),'sha256').hexdigest()==r['source_sha256'],('build source changed',r['module'])
primitive='Quot Quot.mk Quot.lift Quot.ind propext Classical.choice Quot.sound Nat.add Nat.sub Nat.mul Nat.pow Nat.gcd Nat.div Nat.mod Nat.beq Nat.ble Nat.land Nat.lor Nat.xor Nat.shiftLeft Nat.shiftRight String.ofList Char.ofNat List eagerReduce Nat String String.mk Char optParam autoParam semiOutParam outParam'.split()
records=[]
def run(label,cmd,stdout):
 start=time.time();print('Starting',label,flush=True)
 with stdout.open('w') as f:
  p=subprocess.run(cmd,cwd=W,env=e,stdout=f,stderr=subprocess.STDOUT)
 r={'stage':label,'status':p.returncode,'seconds':round(time.time()-start,2)};records.append(r);print(r,flush=True)
 (R/'replay_results.json').write_text(json.dumps(records,indent=2)+'\n')
 if p.returncode:print(stdout.read_text()[-10000:],flush=True);sys.exit(p.returncode)
run('audit modular source against compact candidate',[sys.executable,str(R/'audit_modular_source.py')],W/'pre_export_source_audit.log')
run('compile independent statement signatures',[cfg['lean'],'-j1','-o','StatementReference.olean','StatementReference.lean'],W/'StatementReference.log')
run('compile explicit statement audit',[cfg['lean'],'-j1','--tstack=400000','-o','FinalAudit.olean','FinalAudit.lean'],W/'FinalAudit.log')
text=(W/'FinalAudit.log').read_text();assert 'sorryAx' not in text and 'RiemannFoundation' not in text,text
allowed={'propext','Classical.choice','Quot.sound'}
reported={name:{a.strip() for a in axioms.split(',') if a.strip()} for name,axioms in re.findall(r"'([^']+)' depends on axioms: \[([^\]]*)\]",text)}
assert set(reported)=={'certified_dyadic','certified_cumulative'},reported
assert all(axioms<=allowed for axioms in reported.values()),reported
def digest(path):return hashlib.file_digest(path.open('rb'),'sha256').hexdigest()
proof_sources={'compact_candidate_sha256':digest(R/'Candidate.lean'),'module_source_audit_sha256':digest(R/'source_change_audit.json'),'final_statement_source_sha256':digest(W/'FinalAudit.lean'),'source_loader_sha256':digest(W/'NoInfoRun.lean')}
(R/'lean_elaboration_receipt.json').write_text(json.dumps({'status':'full conditional theorems elaborated and axiom dependencies audited','targets':{k:sorted(v) for k,v in reported.items()},'constant':'893261/1250000','sources':proof_sources,'independent_replay':'not yet established by this receipt'},indent=2)+'\n')
print(text,flush=True)
start=time.time();print('Exporting conditional theorem dependencies',flush=True)
with (W/'conditional.ndjson').open('w') as out,(W/'export.log').open('w') as err:
 p=subprocess.run([str(prefix/'leanexport'),'FinalAudit','--',*primitive,'certified_dyadic','certified_cumulative'],cwd=W,env=e,stdout=out,stderr=err)
records.append({'stage':'export','status':p.returncode,'seconds':round(time.time()-start,2)})
assert p.returncode==0,(W/'export.log').read_text()
with (W/'reference.ndjson').open('w') as out,(W/'reference_export.log').open('w') as err:
 p=subprocess.run([str(prefix/'leanexport'),'StatementReference','--',*primitive,'certified_dyadic','certified_cumulative'],cwd=W,env=e,stdout=out,stderr=err)
assert p.returncode==0,(W/'reference_export.log').read_text()
e.pop('LEAN_PATH',None);e.pop('LEAN_SRC_PATH',None)
e['LD_LIBRARY_PATH']=str(prefix.parent/'lib/lean')+':'+str(prefix.parent/'lib')
matcher=prefix.parent.parent/'runtime/checker/matchrunner'
run('match exact statements, primitives, and permitted axioms',[str(matcher),str(W/'reference.ndjson'),str(W/'conditional.ndjson'),'certified_dyadic','certified_cumulative'],W/'statement_match.log')
expected='0b0a1335b7bba0a6d3ad66cf2b7cd7861a1a4c985553dccfff0e3c983963f762';assert hashlib.file_digest((prefix/'nanoda_bin_pinned').open('rb'),'sha256').hexdigest()==expected
conf={'export_file_path':str(W/'conditional.ndjson'),'use_stdin':False,'permitted_axioms':['propext','Classical.choice','Quot.sound'],'unpermitted_axiom_hard_error':True,'num_threads':1,'nat_extension':True,'string_extension':True,'pp_to_stdout':True,'print_axioms':True,'print_success_message':True}
(W/'nanoda.json').write_text(json.dumps(conf,indent=2)+'\n')
run('nanoda independent replay',[str(prefix/'nanoda_bin_pinned'),'nanoda.json'],W/'nanoda_replay.log')
run('Lean independent export replay',[str(prefix/'leanchecker'),'--from-export','conditional.ndjson'],W/'lean_replay.log')
receipt={'status':'both kernels accepted explicit RH-conditional statements','targets':['certified_dyadic','certified_cumulative'],'bound':'893261/1250000','axioms':['propext','Classical.choice','Quot.sound'],'sources':proof_sources,'lean_version':subprocess.check_output([cfg['lean'],'--version'],text=True).strip(),'nanoda_sha256':expected,'export_sha256':hashlib.file_digest((W/'conditional.ndjson').open('rb'),'sha256').hexdigest(),'reference_sha256':hashlib.file_digest((W/'reference.ndjson').open('rb'),'sha256').hexdigest(),'export_bytes':(W/'conditional.ndjson').stat().st_size,'stages':records}
(R/'verification_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(receipt,flush=True)
