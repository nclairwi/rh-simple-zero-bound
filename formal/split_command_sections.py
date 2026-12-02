"""Load source sections separately, preserving their exact concatenated text.

This gives visible progress between sections and shorter command lifetimes.
It does not create new modules or change declaration visibility or proofs.
"""
from pathlib import Path
import argparse, re, json, hashlib

P = Path(__file__).resolve().parent
W = P / 'work'
ap = argparse.ArgumentParser()
ap.add_argument('--start', type=int, default=15)
args = ap.parse_args()
(W / 'sections').mkdir(exist_ok=True)
rows = []

def fnv(b):
    h = 2166136261
    for x in b:
        h = ((h ^ x) * 16777619) & 0xffffffff
    return h

for i in range(args.start, 26):
    wrapper = W / f'Base{i:02d}.lean'
    original = wrapper.read_text()
    marker = 'import NoInfoRun\n'
    assert marker in original, wrapper
    prefix = original[:original.index(marker) + len(marker)]
    body = (W / f'Base{i:02d}Body.lean').read_text()
    sections = [x for x in re.split(r'(?m)(?=^section Src_)', body) if x]
    assert ''.join(sections) == body
    commands = []
    pieces = []
    for j, section in enumerate(sections):
        filename = f'sections/Base{i:02d}_{j:03d}.lean'
        data = section.encode()
        (W / filename).write_text(section)
        commands.append(f'#run_noinfo "{filename}" {len(data)} {fnv(data)}\n')
        pieces.append({'file': filename, 'sha256': hashlib.sha256(data).hexdigest()})
    wrapper.write_text(prefix + ''.join(commands))
    rows.append({'module': f'Base{i:02d}', 'sections': pieces})
(P / 'section_loader_manifest.json').write_text(json.dumps(rows, indent=2) + '\n')
print('Prepared separate source-section commands for', len(rows), 'pending modules.')
