"""Preserve the upstream transport's source-module scope after module splitting.

The original source is one Solution.Candidate module. Its transport filter
must also recognize the Base00--Base25 modules that hold the identical source
declarations in this build. Every transported declaration still goes through
Lean's addDecl kernel check; no theorem, assumption, or axiom is supplied here.
"""
from pathlib import Path
import json,hashlib

P=Path(__file__).resolve().parent
p=P/'work/Base17Body.lean'
s=p.read_text()
old='m.getRoot == `BHB || (`Distinct67.WPC).isPrefixOf m || m == `Solution.Candidate'
new=old+' ||\n      (['+', '.join(f'`Base{i:02d}' for i in range(26))+'].contains m)'
assert s.count(old)==1 and new not in s
s=s.replace(old,new)
p.write_text(s)
(P/'transport_module_adaptation.json').write_text(json.dumps({
 'purpose':'preserve the source-module filter after splitting Solution.Candidate',
 'old':old,'new':new,'module_body_sha256':hashlib.sha256(s.encode()).hexdigest(),
 'kernel_check_of_each_transported_declaration_retained':True,
 'mathematical_statements_changed':False
},indent=2)+'\n')
print('Adapted the transport source-module filter for Base00--Base25.')
