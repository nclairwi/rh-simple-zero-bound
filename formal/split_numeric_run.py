"""Fallback: split the large numerical check into eleven independent proofs.

Run only after stopping/finishing any build that reads Base10. All declaration
text is taken verbatim from its audited body. No proof is replaced or assumed.
"""
from pathlib import Path
import hashlib, json

P = Path(__file__).resolve().parent
W = P / 'work'
body = (W / 'Base10Body.lean').read_text()
lines = body.splitlines(keepends=True)
assert lines[4].strip() == 'namespace D'
assert lines[16].strip() == 'end D'
assert lines[17].startswith('instance : Inhabited Block')
assert lines[41].startswith('theorem final_with :')
assert lines[-2].strip() == 'end Distinct67.WPF'
assert lines[-1].strip() == 'end Src_Distinct67_WPF_Run'

def fnv(b):
    h = 2166136261
    for x in b:
        h = ((h ^ x) * 16777619) & 0xffffffff
    return h

manifest = {'original_body_sha256': hashlib.sha256(body.encode()).hexdigest(),
            'modules': []}

def emit(name, imports, text):
    data = text.encode()
    filename = name + 'Body.lean'
    (W / filename).write_text(text)
    wrapper = ''.join(f'import {m}\n' for m in imports)
    wrapper += 'import NoInfoRun\n'
    wrapper += f'#run_noinfo "{filename}" {len(data)} {fnv(data)}\n'
    (W / (name + '.lean')).write_text(wrapper)
    manifest['modules'].append({'name': name, 'body': filename,
                               'body_sha256': hashlib.sha256(data).hexdigest()})

emit('NumericRunCommon', ['Base09'],
     'namespace Distinct67.WPF\n' + lines[17] + 'end Distinct67.WPF\n')
checks = []
for i in range(11):
    literal, proof = lines[5+i], lines[19+2*i]
    assert literal.startswith('noncomputable def ')
    assert proof.startswith('theorem out_')
    name = f'NumericRun{i:02d}'
    checks.append(name)
    emit(name, ['NumericRunCommon'], 'namespace Distinct67.WPF\nnamespace D\n'
         + literal + 'end D\n' + proof + 'end Distinct67.WPF\n')

emit('Base10', checks, 'namespace Distinct67.WPF\n' + ''.join(lines[41:-2])
     + 'end Distinct67.WPF\n')
(P / 'numeric_split_manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
print('Prepared 11 exact numerical subproofs and their final combination.')
