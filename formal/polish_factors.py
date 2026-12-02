"""Polish a Gram certificate by linearized least squares; exact check is separate."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
from pathlib import Path
import sys,pickle,time,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from scipy.sparse.linalg import LinearOperator,lsmr
from decode_certificate import ROOT
from optimize_weights import CLASSES
D=pickle.load(open(ROOT/'decoded_certificate.pkl','rb'));M=pickle.load(open(ROOT/'moment_model.pkl','rb'));P,cone,meta=pickle.load(open(ROOT/'sdp_problem.pkl','rb'));c=D['constants'];keys=M['keys'];nk=len(keys)
known=np.array([M['meta'][k][0] is not None for k in keys]);ki=np.where(known)[0];ui=np.where(~known)[0]
O=np.array([float(M['meta'][k][0] or 0) for k in keys]);bounds=np.array([float(M['meta'][k][1]) for k in keys]);h=np.array([list(map(float,M['h'][k])) for k in keys]).T
lam=np.array([z/2**e for z,e in c['lamD']]);obj=np.zeros((3,nk));obj[:,keys.index(0)]=[1,.5,0]
LN=np.array(c['LN'],float)/float(c['QL']);DN=np.array(c['DN'],float)/c['QD'];Mt=LN.T@DN@LN
Fs=[];As=[];indices=[];starts=[0]
for j,bm in enumerate(meta['blocks']):
 n=bm['size'];F=np.array([D['factors'][ri] for _,_,ri in bm['cells']],float)/2**32;Fs.append(F)
 ii,jj=np.tril_indices(n);order=np.lexsort((ii,jj));ii,jj=ii[order],jj[order];wt=np.where(ii==jj,1.,np.sqrt(2));indices.append((ii,jj,wt))
 As.append(-P['A'][meta['blockstarts'][j]:meta['blockstarts'][j]+len(ii),CLASSES[j]*nk:(CLASSES[j]+1)*nk].T.tocsr());starts.append(starts[-1]+n*n)
Rweights=np.r_[bounds[ki],bounds[ki],bounds[ui],bounds[ui],bounds[ui]]
def vec(Z,j):
 ii,jj,w=indices[j];return Z[ii,jj]*w

def residual(v):return np.r_[v[0,ki]-v[2,ki],v[1,ki]-v[2,ki],v[0,ui],v[1,ui],v[2,ui]]
def unres(a):
 r=np.zeros((3,nk));n=len(ki);u=len(ui);r[0,ki]=a[:n];r[1,ki]=a[n:2*n];r[2,ki]=-a[:n]-a[n:2*n]
 for cls in range(3):r[cls,ui]=a[2*n+cls*u:2*n+(cls+1)*u]
 return r

def state(Fs):
 v=obj+lam[:,None]*h
 for j,F in enumerate(Fs):v[CLASSES[j]]-=As[j]@vec(F@F.T,j)
 beta=np.sum((Fs[0]@Fs[0].T)*Mt)+v[2]@O
 r=residual(v);return beta,r,beta-np.sum(np.abs(r)*Rweights)
start=time.time();report=[];target=.8573171613131438;bw=1.
for iteration in range(6):
 beta,r,value=state(Fs);print('STATE',iteration,beta,value,np.linalg.norm(r*Rweights),flush=True);report.append([iteration,beta,value])
 np.savez_compressed(ROOT/'formal/polished_factors.npz',**{f'block_{j}':F for j,F in enumerate(Fs)})
 if value>.857305:break
 def mv(x):
  v=np.zeros((3,nk));db=0.
  for j,F in enumerate(Fs):
   df=x[starts[j]:starts[j+1]].reshape(F.shape);dz=df@F.T+F@df.T;v[CLASSES[j]]-=As[j]@vec(dz,j)
   if j==0:db=np.sum(dz*Mt)
  db+=v[2]@O
  return np.r_[residual(v)*Rweights,db*bw]
 def rmv(y):
  v=unres(y[:-1]*Rweights);v[2]+=y[-1]*bw*O;out=[]
  for j,F in enumerate(Fs):
   sv=-As[j].T@v[CLASSES[j]];ii,jj,w=indices[j];G=np.zeros_like(F);G[ii,jj]=sv/w;G[jj,ii]=sv/w
   if j==0:G+=y[-1]*bw*Mt
   out.append((2*G@F).ravel())
  return np.concatenate(out)
 J=LinearOperator((len(r)+1,starts[-1]),matvec=mv,rmatvec=rmv)
 if iteration==0:
  rng=np.random.default_rng(123);x=rng.normal(size=starts[-1]);y=rng.normal(size=len(r)+1);a=mv(x)@y;b=x@rmv(y);assert abs(a-b)<1e-8*max(1,abs(a),abs(b)),(a,b)
 rhs=np.r_[-r*Rweights,(target-beta)*bw]
 sol=lsmr(J,rhs,damp=1e-7,atol=1e-11,btol=1e-11,maxiter=3000,show=False)
 step=sol[0];print('LSMR',sol[1:8],'stepnorm',np.linalg.norm(step),'seconds',time.time()-start,flush=True)
 candidates=[]
 for alpha in [1.,.5,.25,.125]:
  f=[F+alpha*step[starts[j]:starts[j+1]].reshape(F.shape) for j,F in enumerate(Fs)];bb,rr,vv=state(f);candidates.append((vv,alpha,f));print('TRIAL',alpha,bb,vv,flush=True)
 best=max(candidates,key=lambda t:t[0]);Fs=best[2]
(ROOT/'formal/polish_report.json').write_text(json.dumps(report,indent=2))
print('FINAL',state(Fs)[::2],flush=True)
np.savez_compressed(ROOT/'formal/polished_factors.npz',**{f'block_{j}':F for j,F in enumerate(Fs)})
