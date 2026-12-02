"""Optional fallback: defer analytic imports until the analytic modules.

The first eleven modules use only Lean's core integer/list definitions. Moving
the unchanged analytic imports from Base00 to Base11 lowers the memory used by
the numerical kernel calculations. Run only between builds.
"""
from pathlib import Path
import json, hashlib

P = Path(__file__).resolve().parent
W = P / 'work'
src = (P / 'Candidate.lean').read_text()
header = src[:src.index('/- A formal proof')]
p0, p11 = W / 'Base00.lean', W / 'Base11.lean'
s0, s11 = p0.read_text(), p11.read_text()
assert s0.startswith(header), 'Expected the original import header'
assert s11.startswith('import Base00\n'), 'Expected the analytic chain entry'
p0.write_text('import Lean\n' + s0[len(header):])
p11.write_text(header + s11)
(P / 'numeric_core_imports.json').write_text(json.dumps({
    'adaptation': 'move unchanged analytic imports from Base00 to Base11',
    'original_import_header_sha256': hashlib.sha256(header.encode()).hexdigest(),
    'mathematical_declarations_changed': False
}, indent=2) + '\n')
print('Numerical modules now import Lean core; analytic imports moved to Base11.')
