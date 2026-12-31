import numpy as np,sys,time
sd,secs,init,out=sys.argv[1].split(','),float(sys.argv[2]),sys.argv[3],sys.argv[4]
X=np.concatenate([np.load(f'X{s}.npy') for s in sd]);Y=np.concatenate([np.load(f'Y{s}.npy') for s in sd]).astype('f4')
r=np.random.default_rng(1);n=len(X);mu=X[::50].astype('f4').mean(0);sg=X[::50].astype('f4').std(0)+1e-3
D=[X.shape[1],96,48,1]
if init=='-':W=[r.normal(0,np.sqrt(2/D[i]),(D[i],D[i+1])).astype('f4') for i in range(3)];B=[np.zeros(D[i+1],'f4') for i in range(3)];lr0=2e-3
else:
    z=np.load(init);W=[z[f'W{i}'] for i in range(3)];B=[z[f'B{i}'] for i in range(3)];mu,sg=z['mu'],z['sg'];lr0=1.2e-3
par=W+B;m=[np.zeros_like(p) for p in par];v=[np.zeros_like(p) for p in par];t0=time.time();k=0;ls=0
while time.time()-t0<secs:
    f=(time.time()-t0)/secs;lr=lr0*(.02+.98*(.5+.5*np.cos(np.pi*f)));i=r.integers(0,n,2048);x=(X[i].astype('f4')-mu)/sg;y=Y[i][:,None]
    a=np.maximum(x@W[0]+B[0],0);b=np.maximum(a@W[1]+B[1],0);z=b@W[2]+B[2];p=1/(1+np.exp(-z));g=(p-y)/len(i)
    ls=.99*ls+.01*float(np.mean(np.logaddexp(0,z)-y*z));gb=g@W[2].T*(b>0);ga=gb@W[1].T*(a>0);G=[x.T@ga+1e-6*W[0],a.T@gb,b.T@g,ga.sum(0),gb.sum(0),g.sum(0)];k+=1
    for j,(q,gg) in enumerate(zip(par,G)):m[j]=.9*m[j]+.1*gg;v[j]=.999*v[j]+.001*gg*gg;q-=(lr*(m[j]/(1-.9**k))/(np.sqrt(v[j]/(1-.999**k))+1e-8)).astype('f4')
    if k%3000==0:print(k,round(ls,4),flush=True)
np.savez(out,**{f'W{i}':W[i] for i in range(3)},**{f'B{i}':B[i] for i in range(3)},mu=mu,sg=sg);print('steps',k,'loss',ls)
