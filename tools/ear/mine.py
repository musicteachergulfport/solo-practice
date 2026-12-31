import sys,glob
sys.argv=[sys.argv[0],sys.argv[1]]+sys.argv[2:]
import numpy as np,multiprocessing as mp
import ev
from feat import *
SD=int(sys.argv[2])
def one(a):
    f,sd=a;r=np.random.default_rng(sd);x,nt=load(f[:-9],r);S=spec(x);P=pooled(S,ref(S)*10**(r.uniform(-3,3)/20));T=len(S)-1;fr=np.ceil(nt[:,0]*SR/HOP).astype(int);pi=nt[:,1].astype(int);on=np.full((T+20,128),99)
    for d in(3,2,1,0):
        for s in(-1,1):i=np.clip(fr+s*d,0,T+19);on[i,pi]=np.minimum(on[i,pi],d)
    t=np.arange(T);A=[];Y=[]
    for m in range(24,104):
        X=feats(P,t,np.full(T,m));p=ev.net(X);bad=(on[:T,m]==99)&(p>r.uniform(.02,.25,T))&(t<T-45);pos=on[:T,m]<=1
        hard=pos&(p<.9);k=bad|hard;A.append(X[k].astype('f2'));Y.append(pos[k].astype('i1'))
    return np.concatenate(A),np.concatenate(Y)
if __name__=='__main__':
    fs=sorted(glob.glob('train/*.wav'))
    with mp.Pool(4) as p:R=p.map(one,[(f,SD*1000+i) for i,f in enumerate(fs)],chunksize=1)
    X=np.concatenate([a for a,_ in R]);Y=np.concatenate([b for _,b in R]);np.save(f'X{SD}.npy',X);np.save(f'Y{SD}.npy',Y);print(X.shape,Y.mean())
