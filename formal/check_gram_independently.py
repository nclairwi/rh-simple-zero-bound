"""Check every packed Gram entry against an ordinary integer dot product."""
from pathlib import Path
import sys,pickle,json,time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from decode_certificate import ROOT
D=pickle.load(open(ROOT/'formal/polished_certificate.pkl','rb'));_,_,meta=pickle.load(open(ROOT/'sdp_problem.pkl','rb'));total=0;start=time.time()
for j,b in enumerate(meta['blocks']):
 ids=[ri for _,_,ri in b['cells']]
 for a,ri in enumerate(ids):
  w,fw,rv,sm=D['packed'][ri];F=D['factors'][ri]
  for rj in ids[a:]:
   ww,fw2,rv2,sm2=D['packed'][rj];assert w==ww
   packed=((fw*rv2)>>(78*(w-1))&((1<<78)-1))+(w<<66)-((sm+sm2)<<33)
   direct=sum(x*y for x,y in zip(F,D['factors'][rj]));assert direct==packed,(j,ri,rj);total+=1
 print('Matched block',j,'cumulative entries',total,flush=True)
r={'all_integer_dot_products_match':True,'symmetric_gram_entries':total,'blocks':len(meta['blocks']),'seconds':round(time.time()-start,2)}
(ROOT/'formal/independent_gram_check.json').write_text(json.dumps(r,indent=2)+'\n');print(r,flush=True)
