"""Sections 8.3–8.4. Rebuild inputs using the supplied NumPy RNG order."""
import numpy as np
from model import Network, FOLD, closure, simulate

def draw(seed, large=False):
    rng = np.random.default_rng(seed)
    U = rng.uniform
    if large:
        r = U(-1.95,-1.57,160)
        group = np.arange(160)//40
        prob = np.where(group[:,None]==group,.07,.003)
        B = (rng.random((160,160))<prob)*U(.12,.65,(160,160))
        B[np.arange(1,65),np.arange(64)] += U(2,3.8,64)
        S = np.zeros((160,2))
        S[[0,10,22,45],0] = [3.5,2.8,2.5,2.8]
        S[[5,34,50],1] = [2.5,3.2,2.7]
        np.fill_diagonal(B,0)
        return Network(r,B,S,1.6)
    return sample(rng)

def sample(rng):
    U = rng.uniform
    r = U(-2.05,-1.6,12)
    B = (rng.random((12,12))<.22)*U(.1,3,(12,12))
    np.fill_diagonal(B,0)
    S = (rng.random((12,2))<.25)*U(.1,3.5,(12,2))
    return Network(r,B,S,1.8,10**U(-4,-2.9)), U(.5,2.3,2)

def labels(s):
    return sorted(int(i)+1 for i in s)

def compare(job):
    large,seed,m = job
    if large:
        net,seeds = draw(seed,True),np.full(2,1.6*m)
    else:
        rng = np.random.default_rng(70319)
        for _ in range(seed):
            net,seeds = sample(rng)
    row = dict(seed=seed if large else 70319, trial=None if large else seed, multiplier=m, eps=net.eps,seeds=seeds.tolist())
    for name,surface in [('fold',FOLD),('safe','safe'),('post',-1.)]:
        c = net.guard(surface)
        s,rounds = closure(net,seeds,c)
        a,t = simulate(net,seeds,c)
        row[name] = dict(static=labels(s),ode=labels(a),rounds=rounds,
                         times={str(i+1):float(t[i]) for i in sorted(a)})
    if large:
        row['fixed'] = labels(closure(net,seeds,net.guard(-1.4))[0])
    lower,upper = set(row['fold']['static']),set(row['safe']['static'])
    actual = set(row['fold']['ode'])
    row.update(safe_equal=upper==set(row['safe']['ode']),
               sandwich=lower<=actual<=upper,
               post_contains=set(row['post']['static'])<=set(row['post']['ode']),
               fold_equal=lower==actual,width=len(upper-lower))
    return row
