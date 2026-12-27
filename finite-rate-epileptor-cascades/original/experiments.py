import numpy as np
from scipy.integrate import solve_ivp
from scipy.sparse import csr_matrix, bmat, diags, eye
from scipy.linalg import solve
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
from time import perf_counter
OUT=Path(__file__).resolve().parent
EPS=1/2857
class Network:
 def __init__(self,r,B,P,a=1.6):
  self.r=np.array(r);self.B=np.array(B);self.P=np.array(P);self.a=np.full(len(r),a);self.D=4+self.B.sum(1)+self.P.sum(1);self.n=len(r)
 def W(self,u,I):
  r=self.r[I];return (3*r*r+4*r)*u+(3*r+2)*u*u+u**3
 def Wp(self,u,I):
  x=self.r[I]+u;return 3*x*x+4*x
 def clipped(self,A,c,seed):
  I=np.flatnonzero(~A);B=csr_matrix(self.B[np.ix_(I,I)]);f=(self.P@seed+self.B[:,A]@self.a[A])[I];D=self.D[I];C=c[I];q=np.zeros(len(I))
  for k in range(2000):
   t=f+B@q;lo=np.zeros_like(q);hi=C.copy()
   for _ in range(43):
    m=(lo+hi)/2;z=D*m+self.W(m,I)<t;lo=np.where(z,m,lo);hi=np.where(z,hi,m)
   v=(lo+hi)/2
   if np.max(abs(v-q))<1e-12:q=v;break
   q=v
  else:raise RuntimeError('no convergence')
  return I,q,f+B@q-D*q-self.W(q,I)
 def closure(self,c,seed):
  A=np.zeros(self.n,bool);rounds=[]
  while not A.all():
   I,q,R=self.clipped(A,c,seed);J=I[R>1e-8]
   if not len(J):break
   A[J]=True;rounds.append(J.tolist())
  return A,rounds
 def dual(self,A,c,seed,eps=EPS):
  I,q,R=self.clipped(A,c,seed);H=np.diag(self.D[I]+self.Wp(q,I))-self.B[np.ix_(I,I)];L=1.;allI=np.arange(self.n)
  while np.any(-self.W(np.full(self.n,-L),allI)-self.D*c-self.B.sum(1)*L<0):L*=2
  low=self.W(np.full(self.n,-L),allI)-eps*L;high=self.P@seed+self.B@self.a+self.D*L+eps*c;best=None
  for j in np.flatnonzero(R>1e-8):
   e=np.zeros(len(I));e[j]=1;lam=solve(H.T,e);lam/=lam.sum();v=H.T@lam;delta=lam@R-np.maximum(v*(-L-q),v*(c[I]-q)).sum();T=lam@(high[I]-low[I])/delta
   if delta>0 and (best is None or T<best[0]):best=(T,delta,int(I[j]))
  return best
 def sim(self,c,seed,eps=EPS,T=20,rtol=2e-8):
  A=np.zeros(self.n,bool);u=np.zeros(self.n);w=u.copy();times=np.full(self.n,np.nan);t=0;calls=0
  while t<T and not A.all():
   I=np.flatnonzero(~A);n=len(I);B=csr_matrix(self.B[np.ix_(I,I)]);f=(self.P@seed+self.B[:,A]@self.a[A])[I];D=self.D[I]
   def rhs(t,y):x,z=y[:n],y[n:];return np.r_[(z-self.W(x,I))/eps,f-z-D*x+B@x]
   def jac(t,y):return bmat([[-diags(self.Wp(y[:n],I)/eps),eye(n)/eps],[B-diags(D),-eye(n)]],format='csc')
   def ev(t,y):return np.min(c[I]-y[:n])
   ev.terminal=True;ev.direction=-1
   sol=solve_ivp(rhs,(t,T),np.r_[u[I],w[I]],method='BDF',jac=jac,events=ev,rtol=rtol,atol=rtol/100,max_step=.15)
   if not sol.success:raise RuntimeError(sol.message)
   calls+=sol.nfev;t=sol.t[-1];u[I]=sol.y[:n,-1];w[I]=sol.y[n:,-1]
   if not len(sol.t_events[0]):break
   J=I[u[I]>=c[I]-2e-8];A[J]=True;times[J]=t
  return A,times,calls

def small():
 r=[-1.70,-1.85,-1.65,-1.85,-1.75,-2.1];B=np.zeros((6,6));P=np.zeros((6,2));P[0,:]=2.2;P[2,1]=1.8;B[1,0]=3;B[2,1]=2.4;B[3,2]=2.7;B[4,1]=1.3;B[4,3]=1.3;B[5,4]=.3;B[0,5]=.15;return Network(r,B,P)
def large():
 rng=np.random.default_rng(20261129);n=160;mod=np.arange(n)//40;r=rng.uniform(-1.95,-1.57,n);B=(rng.random((n,n))<np.where(mod[:,None]==mod[None,:],.07,.003))*rng.uniform(.12,.65,(n,n));np.fill_diagonal(B,0)
 for i in range(1,65):B[i,i-1]+=rng.uniform(2,3.8)
 P=np.zeros((n,2));P[[0,10,22,45],0]=[3.5,2.8,2.5,2.8];P[[5,34,50],1]=[2.5,3.2,2.7];return Network(r,B,P)
def scalar(f,eps):
 M=Network([-1.7],[[0]],[[0]]);I=np.array([0]);c=-4/3+1.7
 def rhs(t,y):u,w=y;return [(w-M.W(u,I)[0])/eps,f-w-4*u]
 def ev(t,y):return c-y[0]
 ev.terminal=True;ev.direction=-1
 return solve_ivp(rhs,(0,6),[0,0],events=ev,method='Radau',rtol=1e-9,atol=1e-11,max_step=.04,dense_output=True)
if __name__=='__main__':
 plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False});M=small();seed=np.array([1.6,1.6]);print('small D',M.D,flush=True)
 for x in [-1.4,-4/3,-1.]:
  c=x-M.r;A,R=M.closure(c,seed);S,t,n=M.sim(c,seed);print('small',x,R,np.flatnonzero(S),t,'dual',M.dual(np.zeros(M.n,bool),c,seed),flush=True)
 for s in [[1.6,0],[0,1.6],[1.6,1.6]]:print('seed',s,M.closure(-1.4-M.r,np.array(s))[1],flush=True)
 M=Network([-1.7],[[0]],[[0]]);c=-4/3+1.7;fstar=4*c+M.W(c,[0])[0];fig,ax=plt.subplots(1,2,figsize=(9,3.4),layout='constrained');print('scalar static',fstar,flush=True)
 for eps in [EPS,.002,.01,.05]:
  lo=.8;hi=1.
  for _ in range(19):
   mid=(lo+hi)/2;sol=scalar(mid*fstar,eps)
   if len(sol.t_events[0]):hi=mid
   else:lo=mid
  sol=scalar(fstar,eps);print('scalar',eps,lo,hi,sol.t[-1],flush=True);tt=np.linspace(0,sol.t[-1],200);ax[0].plot(tt,sol.sol(tt)[0]/c,label=f'ε={eps:.4g}');ax[1].scatter(eps,1-(lo+hi)/2,color='#146c80')
 ax[0].axhline(1,color='k',lw=.8);ax[0].set(xlabel='Slow time',ylabel='Fraction of fold displacement');ax[0].legend(fontsize=8);ax[1].set(xscale='log',yscale='log',xlabel='Time-scale ratio ε',ylabel='Relative numerical threshold reduction');fig.savefig(OUT/'scalar.pdf');plt.close(fig)
 M=large();print('large',M.D.max(),np.count_nonzero(M.B),flush=True);fig,ax=plt.subplots(1,2,figsize=(9,3.4),layout='constrained');rows=[]
 for scale in [.55,.75,1.,1.25,1.5]:
  seed=np.array([1.6,1.6])*scale;t0=perf_counter();U,_=M.closure(-1.4-M.r,seed);F,R=M.closure(-4/3-M.r,seed);L,_=M.closure(-1.-M.r,seed);tc=perf_counter()-t0;t0=perf_counter();S,t,n=M.sim(-4/3-M.r,seed);ts=perf_counter()-t0
  assert np.all(~F|S) and np.all(~S|U) and np.all(~L|F)
  print('large scale',scale,L.sum(),F.sum(),S.sum(),U.sum(),len(R),np.nanmax(t) if S.any() else 0,tc,ts,n,flush=True);rows.append([scale,L.sum(),F.sum(),S.sum(),U.sum()])
  if scale==1:ax[1].scatter(np.flatnonzero(S)+1,t[S],s=13)
 rows=np.array(rows);ax[0].fill_between(rows[:,0],rows[:,2],rows[:,4],alpha=.2,label='Fold-count bounds');ax[0].plot(rows[:,0],rows[:,3],'o-',label='Finite ε integration');ax[0].plot(rows[:,0],rows[:,1],'s--',label='Post-fold algebraic core');ax[0].set(xlabel='Seed multiplier',ylabel='Recipient count');ax[0].legend(fontsize=8);ax[1].set(xlabel='Recipient index',ylabel='Fold-contact slow time');fig.savefig(OUT/'network.pdf');plt.close(fig)
