"""Check the already exported candidate after repairing the reference format.

The candidate export is not rewritten. Its SHA-256, complete-build source hashes,
and final statement/axiom receipt must match before it can be reused. Both proof
kernels still check the complete exported proof. The normal fresh workflow is
replay.py; this recovery workflow avoids repeating an unchanged large export.
"""
from pathlib import Path
import hashlib
import json
import os
import resource
import subprocess
import sys
import time

R = Path(__file__).resolve().parent
W = R / 'work'
cfg = json.loads((W / 'lean_environment.json').read_text())
prefix = Path(cfg['lean']).parent
env = os.environ.copy()
env.update(PATH=str(prefix) + ':' + env['PATH'], LEAN_PATH=cfg['LEAN_PATH'],
           LEAN_NUM_THREADS='1', LEAN_ABORT_ON_PANIC='1')
stack_hard = resource.getrlimit(resource.RLIMIT_STACK)[1]
resource.setrlimit(resource.RLIMIT_STACK, (stack_hard, stack_hard))

def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

build = json.loads((W / 'build_results.json').read_text())
assert build[-1]['module'] == 'SourceTail' and all(x['status'] == 0 for x in build)
for row in build:
    assert digest(W / (row['module'] + '.lean')) == row['source_sha256'], row['module']

manifest = json.loads((R / 'candidate_export_manifest.json').read_text())
assert manifest['export_stage']['status'] == 0
candidate = W / 'conditional.ndjson'
assert candidate.stat().st_size == manifest['export_bytes']
assert digest(candidate) == manifest['export_sha256']
assert digest(R / 'lean_elaboration_receipt.json') == manifest['lean_elaboration_receipt_sha256']
elaboration = json.loads((R / 'lean_elaboration_receipt.json').read_text())
allowed = {'propext', 'Classical.choice', 'Quot.sound'}
targets = ['certified_dyadic', 'certified_cumulative']
assert set(elaboration['targets']) == set(targets)
assert all(set(v) <= allowed for v in elaboration['targets'].values())
sources = {
    'compact_candidate_sha256': digest(R / 'Candidate.lean'),
    'module_source_audit_sha256': digest(R / 'source_change_audit.json'),
    'final_statement_source_sha256': digest(W / 'FinalAudit.lean'),
    'source_loader_sha256': digest(W / 'NoInfoRun.lean'),
}
assert sources == elaboration['sources'] == manifest['sources']
assert subprocess.check_output([cfg['lean'], '--githash'], text=True).strip() == 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc'

records = []
def record(label, status, started, log):
    row = {'stage': label, 'status': status, 'seconds': round(time.time() - started, 2)}
    records.append(row)
    (R / 'replay_existing_results.json').write_text(json.dumps(records, indent=2) + '\n')
    print(row, flush=True)
    if status:
        print(log.read_text(errors='replace')[-10000:], flush=True)
        sys.exit(status)

def run(label, command, log):
    print('Starting', label, flush=True)
    started = time.time()
    with log.open('w') as stream:
        process = subprocess.run(command, cwd=W, env=env, stdout=stream, stderr=subprocess.STDOUT)
    record(label, process.returncode, started, log)

run('audit modular source against compact candidate',
    [sys.executable, str(R / 'audit_modular_source.py')], W / 'pre_export_source_audit.log')
assert digest(R / 'source_change_audit.json') == sources['module_source_audit_sha256']
run('compile corrected reference signatures',
    [cfg['lean'], '-j1', '-o', 'StatementReference.olean', 'StatementReference.lean'],
    W / 'StatementReference.log')
reference_source_hash = digest(W / 'StatementReference.lean')
primitive = 'Quot Quot.mk Quot.lift Quot.ind propext Classical.choice Quot.sound Nat.add Nat.sub Nat.mul Nat.pow Nat.gcd Nat.div Nat.mod Nat.beq Nat.ble Nat.land Nat.lor Nat.xor Nat.shiftLeft Nat.shiftRight String.ofList Char.ofNat List eagerReduce Nat String String.mk Char optParam autoParam semiOutParam outParam'.split()
print('Starting export corrected reference statements', flush=True)
started = time.time()
with (W / 'reference.ndjson').open('w') as output, (W / 'reference_export.log').open('w') as error:
    process = subprocess.run([str(prefix / 'leanexport'), 'StatementReference', '--', *primitive, *targets],
                             cwd=W, env=env, stdout=output, stderr=error)
record('export corrected reference statements', process.returncode, started, W / 'reference_export.log')
assert digest(W / 'StatementReference.lean') == reference_source_hash

# The independent checkers receive only exports, with no module search paths.
env.pop('LEAN_PATH', None)
env.pop('LEAN_SRC_PATH', None)
env['LD_LIBRARY_PATH'] = str(prefix.parent / 'lib/lean') + ':' + str(prefix.parent / 'lib')
matcher = prefix.parent.parent / 'runtime/checker/matchrunner'
run('match exact statements, primitives, and permitted axioms',
    [str(matcher), str(W / 'reference.ndjson'), str(candidate), *targets], W / 'statement_match.log')

nanoda_hash = '0b0a1335b7bba0a6d3ad66cf2b7cd7861a1a4c985553dccfff0e3c983963f762'
assert digest(prefix / 'nanoda_bin_pinned') == nanoda_hash
config = {'export_file_path': str(candidate), 'use_stdin': False,
          'permitted_axioms': sorted(allowed), 'unpermitted_axiom_hard_error': True,
          'num_threads': 1, 'nat_extension': True, 'string_extension': True,
          'pp_to_stdout': True, 'print_axioms': True, 'print_success_message': True}
(W / 'nanoda.json').write_text(json.dumps(config, indent=2) + '\n')
run('nanoda independent replay', [str(prefix / 'nanoda_bin_pinned'), 'nanoda.json'],
    W / 'nanoda_replay.log')
run('Lean independent export replay', [str(prefix / 'leanchecker'), '--from-export', str(candidate)],
    W / 'lean_replay.log')

assert digest(candidate) == manifest['export_sha256']
receipt = {
    'status': 'both kernels accepted explicit RH-conditional statements',
    'targets': targets, 'bound': '893261/1250000', 'axioms': sorted(allowed),
    'sources': sources, 'reference_source_sha256': reference_source_hash,
    'lean_elaboration_receipt_sha256': manifest['lean_elaboration_receipt_sha256'],
    'candidate_export_manifest_sha256': digest(R / 'candidate_export_manifest.json'),
    'lean_version': subprocess.check_output([cfg['lean'], '--version'], text=True).strip(),
    'nanoda_sha256': nanoda_hash, 'export_sha256': manifest['export_sha256'],
    'reference_sha256': digest(W / 'reference.ndjson'),
    'export_bytes': candidate.stat().st_size, 'stages': records,
    'reused_export': 'The unchanged candidate export was fingerprinted after successful export; only the reference declaration format was repaired.',
    'stack_limit_bytes': stack_hard, 'module_search_paths_removed_for_checkers': True,
}
(R / 'verification_receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
print(receipt, flush=True)
