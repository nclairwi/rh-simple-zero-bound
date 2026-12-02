"""Replay a frozen, complete proof export without rebuilding its source modules.

Copy this script alongside conditional.ndjson, reference.ndjson, and
matched_export_manifest.json, or use the separate proof-export archive.
The provided runtime must be the pinned runtime prepared by setup_runtime.py
and configure_runtime.py in the source bundle. Nothing is downloaded here.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import resource
import subprocess
import sys
import time


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runtime', type=Path, required=True)
    parser.add_argument('--kernel', choices=['match', 'lean', 'nanoda', 'all'], default='all')
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    runtime = args.runtime.resolve()
    prefix = runtime / 'lean' / 'bin'
    manifest = json.loads((root / 'matched_export_manifest.json').read_text())
    assert manifest['match_stage']['status'] == 0
    candidate = root / 'conditional.ndjson'
    reference = root / 'reference.ndjson'
    assert digest(candidate) == manifest['candidate_export_sha256'], 'candidate fingerprint mismatch'
    assert digest(reference) == manifest['reference_export_sha256'], 'reference fingerprint mismatch'
    assert digest(root / 'StatementReference.lean') == manifest['reference_source_sha256']
    assert digest(root / 'FinalAudit.lean') == manifest['sources']['final_statement_source_sha256']
    targets = ['certified_dyadic', 'certified_cumulative']
    assert set(manifest['targets']) == set(targets)
    assert subprocess.check_output([str(prefix / 'lean'), '--githash'], text=True).strip() == 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc'
    env = os.environ.copy()
    env.pop('LEAN_PATH', None)
    env.pop('LEAN_SRC_PATH', None)
    env.update(PATH=str(prefix) + ':' + env['PATH'], LEAN_NUM_THREADS='1',
               LEAN_ABORT_ON_PANIC='1',
               LD_LIBRARY_PATH=str(prefix.parent / 'lib/lean') + ':' + str(prefix.parent / 'lib'))
    hard = resource.getrlimit(resource.RLIMIT_STACK)[1]
    resource.setrlimit(resource.RLIMIT_STACK, (hard, hard))
    allowed = ['Classical.choice', 'Quot.sound', 'propext']
    config = {
        'export_file_path': str(candidate), 'use_stdin': False,
        'permitted_axioms': allowed, 'unpermitted_axiom_hard_error': True,
        'num_threads': 1, 'nat_extension': True, 'string_extension': True,
        'print_axioms': True, 'print_success_message': True,
    }
    config_path = root / 'review_nanoda.json'
    config_path.write_text(json.dumps(config, indent=2) + '\n')
    commands = {
        'match': [str(runtime / 'runtime/checker/matchrunner'), str(reference), str(candidate), *targets],
        'lean': [str(prefix / 'leanchecker'), '--from-export', str(candidate)],
        'nanoda': [str(prefix / 'nanoda_bin_pinned'), str(config_path)],
    }
    selected = ['match', 'lean', 'nanoda'] if args.kernel == 'all' else [args.kernel]
    if 'nanoda' in selected:
        assert digest(prefix / 'nanoda_bin_pinned') == '0b0a1335b7bba0a6d3ad66cf2b7cd7861a1a4c985553dccfff0e3c983963f762'
    results = []
    for name in selected:
        print('Starting full', name, 'check', flush=True)
        started = time.time()
        check_env = env.copy()
        allocator = ({'MALLOC_ARENA_MAX': '1', 'MALLOC_TRIM_THRESHOLD_': '131072',
                      'MALLOC_MMAP_THRESHOLD_': '131072'} if name == 'nanoda' else {})
        check_env.update(allocator)
        with (root / ('review_' + name + '.log')).open('w') as output:
            process = subprocess.run(commands[name], cwd=root, env=check_env,
                                     stdout=output, stderr=subprocess.STDOUT)
        row = {'check': name, 'status': process.returncode,
               'seconds': round(time.time() - started, 2),
               'binary_sha256': digest(Path(commands[name][0])),
               'allocator_environment': allocator,
               'candidate_sha256': manifest['candidate_export_sha256'],
               'reference_sha256': manifest['reference_export_sha256']}
        results.append(row)
        (root / 'review_run_results.json').write_text(json.dumps(results, indent=2) + '\n')
        print(row, flush=True)
        if process.returncode:
            return process.returncode if process.returncode > 0 else 128 - process.returncode
    return 0


if __name__ == '__main__':
    sys.exit(main())
