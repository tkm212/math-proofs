"""Challenge the numerical claims. Run with OPENBLAS_NUM_THREADS=1."""
from pathlib import Path
import json
import argparse
from concurrent.futures import ProcessPoolExecutor
from itertools import product
import numpy as np
from stress import draw
from model import Network, closure, simulate, W, FOLD

ROOT = Path(__file__).resolve().parent

def solver_check(config):
    scale, method, tol, step = config
    net = draw(20261129, True)
    active, t = simulate(net, np.full(2,1.6*scale), net.guard(-1.),
                         method=method, rtol=tol, max_step=step)
    saved = json.loads((ROOT/f'results/runs/scale-{scale}.json').read_text())
    times = {str(i+1):float(t[i]) for i in sorted(active)}
    old = saved['post']['times']
    lower = set(saved['post']['static'])
    upper = set(saved['safe']['static'])
    if not lower <= {i+1 for i in active} <= upper:
        raise AssertionError('Outside reported enclosure')
    if scale == 1.25 and set(times) != set(old):
        raise AssertionError('1.25 membership changed')
    return dict(multiplier=scale,method=method,rtol=tol,max_step=step,
                count=len(active),last=max(times.values()),times=times,
                missing=sorted(map(int,old.keys()-times.keys())),
                added=sorted(map(int,times.keys()-old.keys())),
                max_common_difference=max(abs(times[i]-old[i]) for i in times.keys() & old.keys()))


def enumerate_coalitions():
    # Test witnesses by direct inequalities. Discard a set only when monotone
    # iteration from zero exceeds a cap. No closure call in the oracle.
    rng = np.random.default_rng(193)
    count = 0
    for k in range(12):
        r = rng.uniform(-2.1,-1.6,5)
        B = rng.uniform(0,3,(5,5))*(rng.random((5,5))<.35)
        np.fill_diagonal(B,0)
        net = Network(r,B,rng.uniform(0,2,(5,2)),1.8)
        seeds = rng.uniform(.3,2.5,2)
        for guard in ('safe',FOLD,-1.):
            c = net.guard(guard)
            protected = set()
            for mask in product((False,True),repeat=5):
                P = np.flatnonzero(mask)
                if not len(P):
                    continue
                count += 1
                x = np.zeros(5)
                x[~np.array(mask)] = net.a
                # One monotone gradient step for g_i(q_i) = input_i.
                M = net.D + 3*r*r+4*r
                def residual(z):
                    return (net.S@seeds+B@z-net.D*z-W(r,z))[P]
                for _ in range(3000):
                    test = x.copy()
                    test[P] += 1e-8
                    if np.all(test[P]<c[P]) and max(residual(test)) < -1e-10:
                        protected.update(P)
                        break
                    x[P] += residual(x)/M[P]
                    if np.any(x[P]>c[P]+1e-10):
                        break
                else:
                    raise ArithmeticError('Unresolved boundary case')
            predicted = closure(net,seeds,c)[0]
            if predicted != set(range(5))-protected:
                raise AssertionError((k,guard))
    print('Coalitions checked',count,'across 36 guard/network combinations')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers',type=int,default=4)
    args = parser.parse_args()
    enumerate_coalitions()
    jobs = [(1.25,'Radau',2e-10,.05)]
    settings = [(2e-8,.05),(2e-9,.05),(2e-10,.05),(2e-11,.05),
                (2e-12,.025),(2e-8,.001),(2e-13,.005)]
    jobs += [(1.5,m,t,h) for t,h in settings for m in ['BDF','Radau']]
    folder = ROOT/'generated'
    folder.mkdir(exist_ok=True)
    with ProcessPoolExecutor(args.workers) as pool, (folder/'sensitivity.jsonl').open('w') as out:
        for r in pool.map(solver_check,jobs):
            print(json.dumps(r),file=out,flush=True)
            print(r['multiplier'],r['method'],r['rtol'],r['max_step'],r['count'],r['last'],flush=True)
