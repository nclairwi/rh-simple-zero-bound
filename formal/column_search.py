"""Seek a stronger certificate without changing the upstream analytic theorem.

Nonnegative weights on individual Gram columns preserve PSD. The search uses
scaled deviations to avoid solver tolerances dwarfing the residuals. Every
candidate must subsequently be rounded and checked in exact arithmetic.
"""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
from pathlib import Path
import sys,pickle,json,time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from scipy import sparse as sp
from scipy.optimize import linprog
from decode_certificate import ROOT
from optimize_weights import CLASSES

def main():
    data=pickle.load(open(ROOT/'decoded_certificate.pkl','rb'))
    model=pickle.load(open(ROOT/'moment_model.pkl','rb'))
    problem,cone,meta=pickle.load(open(ROOT/'sdp_problem.pkl','rb'))
    cache=ROOT/'formal/columns.npz';nk=len(model['keys']);start=time.time()
    c=data['constants'];LN=np.array(c['LN'],float)/float(c['QL']);DN=np.array(c['DN'],float)/c['QD']
    if cache.exists():
        v=np.load(cache);C=sp.csc_matrix((v['data'],v['indices'],v['indptr']),shape=tuple(v['shape']));classes=v['classes'];tr=v['tr'];offsets=v['offsets']
    else:
        mats=[];classes=[];tr=[];offsets=[0]
        for j,bm in enumerate(meta['blocks']):
            n=bm['size'];F=np.array([data['factors'][ri] for _,_,ri in bm['cells']],float)/2**32
            A=-problem['A'][meta['blockstarts'][j]:meta['blockstarts'][j]+n*(n+1)//2,CLASSES[j]*nk:(CLASSES[j]+1)*nk].T.tocsr()
            ii,jj=np.tril_indices(n);order=np.lexsort((ii,jj));ii,jj=ii[order],jj[order]
            weights=np.where(ii==jj,1.,np.sqrt(2))
            blocks=[]
            for lo in range(0,n,32):
                p=F[ii,lo:lo+32]*F[jj,lo:lo+32]*weights[:,None]
                out=A@p;out[np.abs(out)<1e-18]=0
                blocks.append(sp.csc_matrix(out))
            mats.append(sp.hstack(blocks,format='csc'));classes.extend([CLASSES[j]]*n)
            if j==0:
                G=LN@F;tr.extend(np.sum(G*(DN@G),axis=0))
            else:tr.extend([0.]*n)
            offsets.append(offsets[-1]+n)
            print('Built columns',j,n,'nonzeros',mats[-1].nnz,'seconds',round(time.time()-start,1),flush=True)
        C=sp.hstack(mats,format='csc');classes=np.array(classes);tr=np.array(tr);offsets=np.array(offsets)
        np.savez_compressed(cache,data=C.data,indices=C.indices,indptr=C.indptr,shape=C.shape,classes=classes,tr=tr,offsets=offsets)
    nf=C.shape[1]
    known=np.array([model['meta'][k][0] is not None for k in model['keys']])
    O=np.array([float(model['meta'][k][0] or 0) for k in model['keys']])
    bound=np.array([float(model['meta'][k][1]) for k in model['keys']])
    h=np.array([list(map(float,model['h'][k])) for k in model['keys']])
    ls=np.array([z/(1<<e) for z,e in c['lamD']]);base=np.r_[np.ones(nf),ls]
    # Residual rows: two differences for known totals; three coefficients otherwise.
    rmap={};cost_t=[];b0=[]
    for i,k in enumerate(model['keys']):
        for cls in range(2 if known[i] else 3):
            rmap[i,cls]=len(cost_t);cost_t.append(bound[i]);b0.append(([1,.5,0][cls] if k==0 else 0.))
    ri=[];ci=[];vv=[]
    co=C.tocoo()
    for k,j,v in zip(co.row,co.col,co.data):
        cls=classes[j]
        if known[k] and cls==2:
            for t in [0,1]:ri.append(rmap[k,t]);ci.append(j);vv.append(v)
        else:ri.append(rmap[k,cls]);ci.append(j);vv.append(-v)
    for i,k in enumerate(model['keys']):
        for cls in range(2 if known[i] else 3):
            ri.append(rmap[i,cls]);ci.append(nf+cls);vv.append(h[i,cls])
            if known[i]:ri.append(rmap[i,cls]);ci.append(nf+2);vv.append(-h[i,2])
    R=sp.csr_matrix((vv,(ri,ci)),shape=(len(cost_t),nf+3));R.eliminate_zeros()
    beta=np.r_[tr-np.asarray(C.T@O)*(classes==2),0.,0.,np.dot(O,h[:,2])]
    residual=np.asarray(b0)+R@base
    baseline=float(beta@base-np.dot(np.abs(residual),cost_t))
    print('Reproduced float baseline',baseline,'rays',nf,'residual rows',R.shape[0],flush=True)
    scale=1e-5;I=sp.eye(R.shape[0],format='csr')
    A=sp.vstack([sp.hstack([R,-I]),sp.hstack([-R,-I])],format='csc')
    b=np.r_[-residual/scale,residual/scale]
    cost=np.r_[-beta,cost_t]
    bounds=[(-20000.,20000.)]*nf+[(-float(x)/scale,1/scale) for x in ls]+[(0,None)]*R.shape[0]
    print('Solving scaled LP',A.shape,'nonzeros',A.nnz,flush=True)
    result=linprog(cost,A_ub=A,b_ub=b,bounds=bounds,method='highs-ipm',options={'dual_feasibility_tolerance':1e-9,'primal_feasibility_tolerance':1e-9,'time_limit':1200,'small_matrix_value':1e-12,'ipm_optimality_tolerance':1e-11})
    report={'success':result.success,'message':result.message,'baseline':baseline}
    if result.x is not None:
        solution=base+scale*result.x[:nf+3]
        value=float(beta@solution-np.dot(np.abs(np.asarray(b0)+R@solution),cost_t))
        report.update(numerical_value=value,nominal_lp_value=float(beta@base-scale*result.fun),min_weight=float(solution[:nf].min()),max_weight=float(solution[:nf].max()))
        np.savez_compressed(ROOT/'formal/column_candidate.npz',weights=solution[:nf],lambdas=solution[nf:],offsets=offsets)
    (ROOT/'formal/column_search.json').write_text(json.dumps(report,indent=2)+'\n')
    print('RESULT',report,flush=True)

if __name__=='__main__':main()
