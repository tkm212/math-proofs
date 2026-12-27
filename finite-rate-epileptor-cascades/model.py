"""Progressive guard model, equations (5), (8), (16), (21)."""
from dataclasses import dataclass
import numpy as np
from scipy.integrate import solve_ivp
from scipy.sparse import bmat, diags, eye, csr_matrix

EPS = 1/2857
FOLD = -4/3

def W(r, u):
    return u*(3*r*r+4*r+u*(3*r+2+u))

def slope(r, u):
    x = r+u
    return x*(3*x+4)

@dataclass
class Network:
    r: np.ndarray
    B: np.ndarray  # target rows, source columns
    S: np.ndarray
    a: float
    eps: float = EPS

    @property
    def D(self):
        return 4+self.B.sum(1)+self.S.sum(1)

    def guard(self, surface):
        if surface == 'safe':
            surface = (-4-np.sqrt(16+12*(self.eps+2*np.sqrt(self.eps*self.D))))/6
        c = surface-self.r
        if not np.all((c>0)&(c<=self.a)&(c+self.r<=-2/3+1e-12)):
            raise ValueError('Invalid guard')
        return c

    def resting(self, active, seeds):
        idx = np.flatnonzero(~active)
        drive = self.S@seeds + self.B@(self.a*active)
        return idx, self.r[idx], self.D[idx], self.B[np.ix_(idx,idx)], drive[idx]

def closure(net, seeds, c, certificates=None):
    """Return zero-based set and one-based parallel rounds. Float sign tolerance 1e-10."""
    active = np.zeros(len(c), bool)
    rounds = []
    while not active.all():
        idx,r,D,B,f = net.resting(active,seeds)
        cap = c[idx]
        q = np.zeros_like(cap)
        for _ in range(2000):
            drive = f+B@q
            lo,hi = np.zeros_like(cap), cap.copy()
            for _ in range(46):
                mid = (lo+hi)/2
                small = W(r,mid)+D*mid < drive
                lo,hi = np.where(small,mid,lo), np.where(small,hi,mid)
            if np.max(abs(hi-q)) < 2e-13:
                q = hi
                break
            q = hi
        else:
            raise RuntimeError('Clipped iteration failed')
        R = f+B@q-D*q-W(r,q)
        hit = R>1e-10
        if np.any(hit & (q<cap-1e-10)) or min(R)<-1e-10:
            raise ArithmeticError('Inconsistent fixed point')
        if certificates is not None:
            certificates.append((idx,q,R))
        if not hit.any():
            break
        rounds.append((idx[hit]+1).tolist())
        active[idx[hit]] = True
    return set(np.flatnonzero(active)), rounds

def simulate(net, seeds, c, horizon=20, *, method='BDF', rtol=2e-8, max_step=.15):
    """Stop at earliest contact, retain surviving states, rebuild reduced Jacobian."""
    times = np.full(len(c), np.inf)
    u,w = np.zeros_like(c), np.zeros_like(c)
    t = 0.
    while t<horizon and np.isinf(times).any():
        idx,r,D,B,f = net.resting(np.isfinite(times),seeds)
        n,e = len(r),net.eps
        I = eye(n,format='csc')
        K = csr_matrix(B)-diags(D)
        def rhs(t,y):
            x,z = y[:n],y[n:]
            return np.r_[(z-W(r,x))/e, f+K@x-z]
        def jac(t,y):
            return bmat([[diags(-slope(r,y[:n])/e),I/e],[K,-I]],format='csc')
        def event(t,y):
            return np.min(c[idx]-y[:n])
        event.terminal = True
        event.direction = -1
        sol = solve_ivp(rhs,(t,horizon),np.r_[u[idx],w[idx]],method=method,
                        jac=jac,rtol=rtol,atol=rtol/100,max_step=max_step,events=event)
        if not sol.success:
            raise RuntimeError(sol.message)
        t = sol.t[-1]
        u[idx],w[idx] = sol.y[:n,-1],sol.y[n:,-1]
        if sol.status == 0:
            break
        gap = c[idx]-u[idx]
        times[idx[gap<=gap.min()+1e-10]] = t
    return set(np.flatnonzero(np.isfinite(times))), times
