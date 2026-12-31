import sys,glob,numpy as np,multiprocessing as mp
from feat import *
def one(a):
    f,sd=a;r=np.random.default_rng(sd);x,nt=load(f[:-9],r);S=spec(x);P=pooled(S,ref(S)*10**(r.uniform(-6,6)/20));T=len(S);fr=np.ceil(nt[:,0]*SR/HOP).astype(int);pi=nt[:,1].astype(int);on=np.full((T+20,128),99)
    for d in(3,2,1,0):
        for s in(-1,1):on[np.clip(fr+s*d,0,T+19),pi]=np.minimum(on[np.clip(fr+s*d,0,T+19),pi],d)
    t=[];m=[];y=[]
    def add(a,b,l):t.append(a);m.append(b);y.append(np.full(len(a),l))
    for d in(-1,0,1):add(np.maximum(fr+d,0),pi,1)
    # not struck: octaves, fifths and neighbours of real notes, the same note later, and anything at all
    def neg(a,b):
        k=(a>=0)&(a<T)&(b>=21)&(b<=108);a,b=a[k],b[k];k=on[a,b]==99;add(a[k],b[k],0)
    for iv in(-24,-12,12,24,19,-19,7,-7,28,1,-1,2,-2,5,-5,4,3,-3):
        neg(fr+r.integers(-2,3,len(fr)),pi+iv)
    for _ in range(5):neg(fr+r.integers(4,45,len(fr)),pi)
    for _ in range(3):neg(fr-r.integers(4,10,len(fr)),pi)
    for _ in range(4):neg(r.integers(0,T,len(fr)),r.choice(pi,len(fr)))
    for _ in range(3):neg(fr+r.integers(-2,3,len(fr)),r.integers(28,100,len(fr)))
    t,m,y=map(np.concatenate,(t,m,y));k=t<T-1;return feats(P,t[k],m[k]).astype('f2'),y[k].astype('i1')
if __name__=='__main__':
    fs=sorted(glob.glob('train/*.wav'));sd=int(sys.argv[1])
    with mp.Pool(4) as p:R=p.map(one,[(f,sd*1000+i) for i,f in enumerate(fs)],chunksize=1)
    X=np.concatenate([a for a,_ in R]);Y=np.concatenate([b for _,b in R]);np.save(f'X{sd}.npy',X);np.save(f'Y{sd}.npy',Y);print(X.shape,Y.mean())
