"""Round a numerical Gram candidate and evaluate the ORIGINAL exact checker bound."""
from pathlib import Path
import sys,pickle,json,time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from fractions import Fraction as Q
from decode_certificate import ROOT,block_output
from optimize_weights import build,evaluate
D=pickle.load(open(ROOT/'decoded_certificate.pkl','rb'));_,_,meta=pickle.load(open(ROOT/'sdp_problem.pkl','rb'));f=np.load(ROOT/'formal/polished_factors.npz');start=time.time()
for j,bm in enumerate(meta['blocks']):
 F=f[f'block_{j}'];assert np.max(np.abs(F))<2;Z=np.rint(F*2**32).astype(np.int64);n=len(F)
 for i,(_,_,ri) in enumerate(bm['cells']):
  z=list(map(int,Z[i]));digits=[v+2**33 for v in z];D['factors'][ri]=z;D['packed'][ri]=(n,sum(d<<(78*k) for k,d in enumerate(digits)),sum(d<<(78*k) for k,d in enumerate(reversed(digits))),sum(digits))
 D['outputs'][j]=block_output(D,D['blocks'][j]);print('Exact block',j,'seconds',time.time()-start,flush=True)
model=build(D);lam=[Q(z,2**e) for z,e in D['constants']['lamD']];value,parts=evaluate(model,[Q(1)]*11,lam,(Q(1),Q(1,2),Q(0)),False);simple=2*value-1
r={'distinct_exact':str(value),'distinct_decimal':float(value),'simple_exact':str(simple),'simple_decimal':float(simple),'meets_target':simple>=Q(893261,1250000),'parts':parts,'envelope':False,'status':'Exact finite original-checker evaluation. Full theorem verification is recorded separately in the Lean elaboration and independent replay receipts.'}
(ROOT/'formal/polished_exact.json').write_text(json.dumps(r,indent=2)+'\n');pickle.dump(D,open(ROOT/'formal/polished_certificate.pkl','wb'),protocol=5);print({k:v for k,v in r.items() if not k.endswith('_exact')},flush=True)
