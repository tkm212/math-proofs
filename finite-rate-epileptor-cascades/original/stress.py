from experiments import *
rng=np.random.default_rng(70319);N=36;exact=0;foldok=0;postok=0;foldgap=[];dcount=[];maxrecr=0
for k in range(N):
 n=12;r=rng.uniform(-2.05,-1.6,n);B=(rng.random((n,n))<.22)*rng.uniform(.1,3.,(n,n));np.fill_diagonal(B,0);P=(rng.random((n,2))<.25)*rng.uniform(.1,3.5,(n,2));M=Network(r,B,P,a=1.8);eps=10**rng.uniform(-4,-2.9);seed=rng.uniform(.5,2.3,2)
 x=(-4-np.sqrt(16+12*(eps+2*np.sqrt(eps*M.D))))/6;cs=x-r;cf=-4/3-r;cp=-1-r
 U,_=M.closure(cs,seed);F,_=M.closure(cf,seed);L,_=M.closure(cp,seed);S,_,_=M.sim(cs,seed,eps);Q,_,_=M.sim(cf,seed,eps);J,_,_=M.sim(cp,seed,eps)
 exact+=np.array_equal(U,S);foldok+=np.all(~F|Q) and np.all(~Q|U);postok+=np.all(~L|J);foldgap.append(U.sum()-F.sum());dcount.append(Q.sum()-F.sum());maxrecr=max(maxrecr,int(Q.sum()))
print('random stress',N,exact,foldok,postok,'mean width',np.mean(foldgap),'max width',max(foldgap),'extra fold contacts',sum(dcount),'max recruited',maxrecr)
M=small();c=-1.4-M.r;s=np.array([.7,.7]);print('synergy',[M.closure(c,np.array(ss))[1] for ss in [(0,0),(.7,0),(0,.7),(.7,.7)]],M.sim(c,s)[1]);
# Adaptive guards and separate post-fold simulations at whole-brain scale.
M=large();m=EPS+2*np.sqrt(EPS*M.D);x=(-4-np.sqrt(16+12*m))/6;c=x-M.r;print('adaptive guard range',x.min(),x.max());rows=[]
for scale in [.55,.75,1,1.25,1.5]:
 s=np.array([1.6,1.6])*scale;U,_=M.closure(c,s);F,_=M.closure(-4/3-M.r,s);L,_=M.closure(-1-M.r,s);Q,t,_=M.sim(-4/3-M.r,s);S,_,_=M.sim(c,s);J,_,_=M.sim(-1-M.r,s)
 print('adaptive',scale,L.sum(),J.sum(),F.sum(),Q.sum(),U.sum(),S.sum(),flush=True);rows.append([scale,L.sum(),J.sum(),F.sum(),Q.sum(),U.sum()]);assert np.array_equal(U,S) and np.all(~F|Q) and np.all(~Q|U) and np.all(~L|J)
rows=np.array(rows);plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False});fig,ax=plt.subplots(1,2,figsize=(9,3.4),layout='constrained');ax[0].fill_between(rows[:,0],rows[:,3],rows[:,5],alpha=.22,label='Fold-count enclosure');ax[0].plot(rows[:,0],rows[:,4],'o-',label='Fold-contact integration');ax[0].set(xlabel='Seed amplitude multiplier',ylabel='Recipient count');ax[0].legend(fontsize=8);ax[1].plot(rows[:,0],rows[:,1],'s--',label='Post-fold guaranteed count');ax[1].plot(rows[:,0],rows[:,2],'o-',label='Post-fold integration');ax[1].set(xlabel='Seed amplitude multiplier',ylabel='Recipient count');ax[1].legend(fontsize=8);fig.savefig(OUT/'adaptive.pdf')
