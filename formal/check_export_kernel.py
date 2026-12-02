"""Replay one complete, already statement-matched export and record memory use.

This never substitutes axioms for proved lemmas and never skips declarations.
Only successful full replays of both kernels produce verification_receipt.json.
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
kernel = sys.argv[1] if len(sys.argv) == 2 else ''
assert kernel in {'lean', 'nanoda'}, 'usage: check_export_kernel.py lean|nanoda'
cfg = json.loads((W / 'lean_environment.json').read_text())
prefix = Path(cfg['lean']).parent
manifest = json.loads((R / 'matched_export_manifest.json').read_text())
assert manifest['match_stage']['status'] == 0

def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

candidate = W / 'conditional.ndjson'
assert digest(candidate) == manifest['candidate_export_sha256']
assert digest(W / 'reference.ndjson') == manifest['reference_export_sha256']
assert digest(W / 'StatementReference.lean') == manifest['reference_source_sha256']
assert digest(W / 'statement_match.log') == manifest['match_log_sha256']
source_paths = {'compact_candidate_sha256': R / 'Candidate.lean',
                'module_source_audit_sha256': R / 'source_change_audit.json',
                'final_statement_source_sha256': W / 'FinalAudit.lean',
                'source_loader_sha256': W / 'NoInfoRun.lean'}
assert {k: digest(v) for k, v in source_paths.items()} == manifest['sources']
allowed = {'propext', 'Classical.choice', 'Quot.sound'}
elaboration = json.loads((R / 'lean_elaboration_receipt.json').read_text())
assert set(elaboration['targets']) == set(manifest['targets'])
assert all(set(x) <= allowed for x in elaboration['targets'].values())
assert elaboration['sources'] == manifest['sources']

env = os.environ.copy()
env.pop('LEAN_PATH', None)
env.pop('LEAN_SRC_PATH', None)
env.update(PATH=str(prefix) + ':' + env['PATH'], LEAN_NUM_THREADS='1', LEAN_ABORT_ON_PANIC='1',
           LD_LIBRARY_PATH=str(prefix.parent / 'lib/lean') + ':' + str(prefix.parent / 'lib'))
# Keep glibc from retaining large freed allocations between declarations.
# These documented allocator settings change memory reclamation only, not
# the pinned checker, its declarations, or its strict axiom policy.
allocator_options = ({'MALLOC_ARENA_MAX': '1', 'MALLOC_TRIM_THRESHOLD_': '131072',
                      'MALLOC_MMAP_THRESHOLD_': '131072'} if kernel == 'nanoda' else {})
env.update(allocator_options)
stack_hard = resource.getrlimit(resource.RLIMIT_STACK)[1]
resource.setrlimit(resource.RLIMIT_STACK, (stack_hard, stack_hard))
assert subprocess.check_output([cfg['lean'], '--githash'], text=True).strip() == 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc'

if kernel == 'lean':
    binary = prefix / 'leanchecker'
    command = [str(binary), '--from-export', str(candidate)]
    checker_config = None
else:
    binary = prefix / 'nanoda_bin_pinned'
    assert digest(binary) == '0b0a1335b7bba0a6d3ad66cf2b7cd7861a1a4c985553dccfff0e3c983963f762'
    checker_config = json.loads((W / 'nanoda.json').read_text())
    assert set(checker_config['permitted_axioms']) == allowed
    assert checker_config['unpermitted_axiom_hard_error'] is True
    assert checker_config['num_threads'] == 1
    assert Path(checker_config['export_file_path']) == candidate
    command = [str(binary), 'nanoda.json']

def memory_available():
    try:
        for line in Path('/proc/meminfo').read_text().splitlines():
            if line.startswith('MemAvailable:'):
                return int(line.split()[1])
    except OSError:
        pass
    return None

log = W / (kernel + '_replay.log')
started = time.time()
peak_rss = 0
minimum_available = memory_available()
print('Starting full', kernel, 'export replay', flush=True)
with log.open('w') as output:
    process = subprocess.Popen(command, cwd=W, env=env, stdout=output, stderr=subprocess.STDOUT)
    while process.poll() is None:
        try:
            stats = Path(f'/proc/{process.pid}/status').read_text().splitlines()
            rss = next(int(x.split()[1]) for x in stats if x.startswith('VmRSS:'))
            peak_rss = max(peak_rss, rss)
        except (OSError, StopIteration):
            rss = None
        available = memory_available()
        if available is not None:
            minimum_available = available if minimum_available is None else min(minimum_available, available)
        progress = {'kernel': kernel, 'running': True, 'seconds': round(time.time() - started, 1),
                    'rss_kib': rss, 'peak_rss_kib': peak_rss, 'available_memory_kib': available}
        temporary = R / 'kernel_progress.json.partial'
        temporary.write_text(json.dumps(progress) + '\n')
        temporary.replace(R / 'kernel_progress.json')
        time.sleep(5)
    status = process.wait()

peak_rss = max(peak_rss, resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
result = {'kernel': kernel, 'status': status, 'seconds': round(time.time() - started, 2),
          'peak_rss_kib': peak_rss, 'minimum_available_memory_kib': minimum_available,
          'export_sha256': manifest['candidate_export_sha256'], 'binary_sha256': digest(binary),
          'config': checker_config, 'stack_limit_bytes': stack_hard,
          'allocator_environment': allocator_options,
          'module_search_paths_removed': True, 'targets': manifest['targets'],
          'matched_export_manifest_sha256': digest(R / 'matched_export_manifest.json')}
(R / (kernel + '_export_replay_result.json')).write_text(json.dumps(result, indent=2) + '\n')
(R / 'kernel_progress.json').write_text(json.dumps(dict(result, running=False)) + '\n')
print(result, flush=True)
if status:
    print(log.read_text(errors='replace')[-6000:], flush=True)
    sys.exit(status if status >= 0 else 128 - status)
assert digest(candidate) == manifest['candidate_export_sha256']

results = []
for name in ['lean', 'nanoda']:
    path = R / (name + '_export_replay_result.json')
    if not path.exists():
        break
    row = json.loads(path.read_text())
    if row['status'] != 0 or row['export_sha256'] != manifest['candidate_export_sha256']:
        break
    assert row['matched_export_manifest_sha256'] == digest(R / 'matched_export_manifest.json')
    results.append(row)
if len(results) == 2:
    receipt = {'status': 'both kernels accepted explicit RH-conditional statements',
               'targets': manifest['targets'], 'bound': '893261/1250000', 'axioms': sorted(allowed),
               'sources': manifest['sources'], 'reference_source_sha256': manifest['reference_source_sha256'],
               'export_sha256': manifest['candidate_export_sha256'],
               'reference_sha256': manifest['reference_export_sha256'],
               'export_bytes': candidate.stat().st_size,
               'lean_version': subprocess.check_output([cfg['lean'], '--version'], text=True).strip(),
               'comparison': manifest['match_stage'], 'kernel_replays': results,
               'stages': [{'stage': x['kernel'] + ' independent export replay', 'status': x['status'],
                           'seconds': x['seconds']} for x in results]}
    (R / 'verification_receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print('Both complete kernel replays passed.', flush=True)
