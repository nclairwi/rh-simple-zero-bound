"""Preserve expensive proof exports with their exact, completed check results."""
from pathlib import Path
import hashlib
import io
import json
import tarfile


ROOT = Path(__file__).resolve().parent
WORK = ROOT / 'work'
DEST = ROOT.parent.parent / 'RH_Simple_Zero_Proof_Exports.tar.gz'
ARCHIVE_ROOT = 'RH_Simple_Zero_Proof_Exports'


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


manifest = json.loads((ROOT / 'matched_export_manifest.json').read_text())
assert manifest['match_stage']['status'] == 0
assert digest(WORK / 'conditional.ndjson') == manifest['candidate_export_sha256']
assert digest(WORK / 'reference.ndjson') == manifest['reference_export_sha256']
assert digest(WORK / 'StatementReference.lean') == manifest['reference_source_sha256']
assert digest(WORK / 'FinalAudit.lean') == manifest['sources']['final_statement_source_sha256']
progress_path = ROOT / 'kernel_progress.json'
if progress_path.exists():
    assert not json.loads(progress_path.read_text()).get('running'), 'wait for active replay before packaging final results'

files = {
    'conditional.ndjson': WORK / 'conditional.ndjson',
    'reference.ndjson': WORK / 'reference.ndjson',
    'FinalAudit.lean': WORK / 'FinalAudit.lean',
    'StatementReference.lean': WORK / 'StatementReference.lean',
    'verify_frozen_exports.py': ROOT / 'verify_frozen_exports.py',
    'LICENSE': ROOT / 'LICENSE',
}
for name in [
    'lean_elaboration_receipt.json', 'candidate_export_manifest.json',
    'matched_export_manifest.json', 'lean_export_replay_result.json',
    'nanoda_export_replay_result.json', 'verification_receipt.json',
    'replay_existing_results.json', 'benchmark_comparison.json',
]:
    path = ROOT / name
    if path.exists():
        files[name] = path
for name in ['statement_match.log', 'FinalAudit.log', 'SourceTail.log', 'lean_replay.log', 'nanoda_replay.log']:
    path = WORK / name
    if path.exists():
        files['logs/' + name] = path
runtime_cfg = json.loads((WORK / 'lean_environment.json').read_text())
runtime = Path(runtime_cfg['lean']).parents[2]
for path in sorted((runtime / 'runtime/licenses').glob('*')):
    if path.is_file():
        files['upstream_licenses/' + path.name] = path

status = {}
for kernel in ['lean', 'nanoda']:
    path = ROOT / (kernel + '_export_replay_result.json')
    if path.exists():
        result = json.loads(path.read_text())
        assert result['export_sha256'] == manifest['candidate_export_sha256']
        status[kernel] = 'PASSED (exit 0)' if result['status'] == 0 else f'NO SUCCESSFUL VERDICT (exit {result["status"]})'
    else:
        status[kernel] = 'No successful standalone replay receipt'

readme = f'''# Frozen proof exports: RH-conditional simple-zero bound

The precise claim is an asymptotic simple-zero lower bound of
893261 / 1250000 = 0.7146088, **assuming the Riemann hypothesis**.
Both (T, 2T] and (0, T] count windows are covered. Every positive epsilon
is permitted; a sufficiently large threshold T is then asserted.

This is a small numerical certificate refinement of Kristian Muri
Knausgård's 71.46% certificate and analytic framework in
https://github.com/josusanmartin/riemann at commit
cf8b7c25f199e3f535a0d823c0fdbc012420b0fd, preserving the original
attributions to Xu and Bui–Heath-Brown. It is not a proof of RH, a
72% bound, or a proof that all zeros are simple. No project acceptance
or publication is claimed.

## Recorded verification status

| Check | Result |
|---|---|
| Complete source elaboration in Lean | PASSED |
| Literal target statement and standard-axiom audit | PASSED |
| Independent statement/primitive/axiom comparison | PASSED |
| Standalone Lean full export replay | {status['lean']} |
| Nanoda full export replay | {status['nanoda']} |

The enclosed logs and JSON results are authoritative. A killed or
interrupted checker is not counted as a successful check. Both-kernel
success is asserted only when verification_receipt.json exists.

`conditional.ndjson` is the complete actual proof dependency closure.
Its permitted axioms are exactly propext, Classical.choice, and Quot.sound.
RH is an explicit theorem argument. `reference.ndjson` is a separate
statement specification: reference-only axioms supply theorem-shaped
expected signatures for the matcher. They are never imported by the
candidate proof and are not themselves offered as a proof.

## Review without rebuilding the proof modules

Use the source archive RH_Simple_Zero_Research.zip to run
`formal/setup_runtime.py` followed by `formal/configure_runtime.py`.
These download and check the pinned Linux runtime. No source-module
build or proof re-export is needed to replay this archive.

Lean version: 4.35.0, git eb6cafb7290e8bd5f2937522d8d804f58f02bafc.
Nanoda: pinned 0.4.32 release binary, SHA-256
0b0a1335b7bba0a6d3ad66cf2b7cd7861a1a4c985553dccfff0e3c983963f762.

From the extracted export directory:

```bash
sha256sum -c SHA256SUMS
python3 verify_frozen_exports.py --runtime /absolute/path/to/rh-formal-runtime --kernel all
```

Use `--kernel match`, `--kernel lean`, or `--kernel nanoda` to run an
individual check. Run the heavyweight checkers sequentially with
sufficient RAM; no bound on the required memory is asserted. The helper
removes module-search paths, preserves strict axiom checks, and writes
fresh results to review_run_results.json without changing the original
recorded receipts. Original source and further reproduction details are
in RH_Simple_Zero_Research.zip.

## Export fingerprints

Candidate: {manifest['candidate_export_sha256']}

Reference: {manifest['reference_export_sha256']}
'''
generated = {'README.md': readme.encode()}
lines = [f'{digest(path)}  {name}' for name, path in sorted(files.items())]
lines.extend(f'{hashlib.sha256(data).hexdigest()}  {name}' for name, data in sorted(generated.items()))
generated['SHA256SUMS'] = ('\n'.join(lines) + '\n').encode()
temporary = DEST.with_suffix('.gz.partial')
with tarfile.open(temporary, 'w:gz', compresslevel=6) as archive:
    for name, path in sorted(files.items()):
        archive.add(path, arcname=ARCHIVE_ROOT + '/' + name, recursive=False)
    for name, data in sorted(generated.items()):
        item = tarfile.TarInfo(ARCHIVE_ROOT + '/' + name)
        item.size = len(data)
        item.mode = 0o644
        archive.addfile(item, io.BytesIO(data))
temporary.replace(DEST)
package = {'filename': DEST.name, 'bytes': DEST.stat().st_size,
           'sha256': digest(DEST), 'status': status}
(ROOT / 'compiled_export_package_manifest.json').write_text(json.dumps(package, indent=2) + '\n')
print(json.dumps(dict(package, path=str(DEST)), indent=2))
