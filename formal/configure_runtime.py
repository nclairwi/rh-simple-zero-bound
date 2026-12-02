"""Configure local paths for the pinned RH-conditional Lean build."""
from pathlib import Path
import json,urllib.request,hashlib
P=Path(__file__).resolve().parent;W=P/'work';root=P.parents[1]/'tmp/rh-formal-runtime';W.mkdir(exist_ok=True);(W/'ChallengeDeps').mkdir(exist_ok=True)
assert (root/'lean/bin/lean').exists(),'Run setup_runtime.py first'
link=W/'ChallengeDeps.olean'
if not link.exists():link.symlink_to(root/'runtime/deps/zeta/ChallengeDeps.olean')
spec='import LegacyFinsetSyntax\nimport ChallengeDeps\nimport Main\nnoncomputable section\ndef currentRecordKappa : ℝ := 7146 / 10000\ndef candidateKappa : ℝ := 893261 / 1250000\nend\n'
p=W/'ChallengeDeps/CandidateSpec.lean'
if not p.exists() or p.read_text()!=spec:p.write_text(spec)
paths=[W,root/'runtime/interface',root/'runtime/compat',*sorted((root/'runtime/deps').iterdir()),root/'lean/lib/lean']
(W/'lean_environment.json').write_text(json.dumps({'lean':str(root/'lean/bin/lean'),'LEAN_PATH':':'.join(map(str,paths))},indent=2)+'\n')
exe=root/'lean/bin/nanoda_bin_pinned';sha='0b0a1335b7bba0a6d3ad66cf2b7cd7861a1a4c985553dccfff0e3c983963f762'
if not exe.exists():
 data=urllib.request.urlopen('https://github.com/josusanmartin/riemann/releases/download/nanoda-worker-0.4.32-1/nanoda_bin-linux-x86_64',timeout=90).read();assert hashlib.sha256(data).hexdigest()==sha;exe.write_bytes(data);exe.chmod(0o755)
assert hashlib.file_digest(exe.open('rb'),'sha256').hexdigest()==sha
print('Configured exact Lean 4.35 runtime and pinned nanoda checker')
