import sys,glob,numpy as np,multiprocessing as mp
from feat import *
z=np.load(sys.argv[1]);W=[z[f'W{i}'] for i in range(3)];B=[z[f'B{i}'] for i in range(3)];mu,sg=z['mu'],z['sg'];DEG='deg' in sys.argv
def net(X):
    a=np.maximum((X-mu)/sg@W[0]+B[0],0);b=np.maximum(a@W[1]+B[1],0);return 1/(1+np.exp(-(b@W[2]+B[2])[:,0]))
def roll(x):
    S=spec(x);P=pooled(S,ref(S));T=len(S);O=np.zeros((T,128),'f4');t=np.arange(T)
    for m in range(24,104):O[:,m]=net(feats(P,t,np.full(T,m)))
    return O
def one(a):
    f,sd=a;r=np.random.default_rng(sd);x,nt=load(f[:-9],r if DEG else None,None if DEG else 0);return f,roll(x),nt
def judge(O,nt,r,qe,qx,win=.18):
    """plant mistakes in the 'printed' music, then check it the way the page will"""
    F=SR/HOP;n=len(nt);exp=[];kind=r.choice(3,n,p=[.88,.08,.04]);R={k:[0,0] for k in('ok','sub','miss','extra')};played={}
    for(t,p,v),k in zip(nt,kind):
        j=np.clip(r.normal(0,.03),-.09,.09)
        near={int(q) for q in nt[np.abs(nt[:,0]-t)<.3,1]};alt=[d for d in(1,-1,2,-2,3,-3,4,-4) if int(p)+d not in near]
        if k==1 and alt:exp.append((t+j,int(p)+int(r.choice(alt)),'sub'));played.setdefault('w',[]).append((t,int(p)))
        else:
            exp.append((t+j,int(p),'ok'))
            c=[d for d in(3,4,5,7,-3,-4,-5,12,-12) if int(p)+d not in near]
            if k==2 and c:exp.append((t+j,int(p)+int(r.choice(c)),'miss'))
    late=[]
    E={}
    for t,p,k in exp:
        a,b=int((t-win)*F),int((t+win)*F)+1;s=O[max(a,0):b,p]
        h=len(s) and s.max()>qe;R[k][0]+=bool(h);R[k][1]+=1
        E.setdefault(p,[]).append(t)
        if h and k=='ok':late.append((max(a,0)+int(s.argmax()))/F)
    # clear notes that are not printed anywhere near
    pk=(O>qx)&(O>=np.roll(O,1,0))&(O>np.roll(O,-1,0));w=[tuple(q) for q in played.get('w',[])];hit=set()
    last={}
    for t,p in zip(*np.nonzero(pk)):
        s=t/F
        if any(abs(s-e)<win+.05 for e in E.get(p,[])) or s-last.get(p,-9)<.12:continue
        last[p]=s;g=[i for i,(a,q) in enumerate(w) if q==p and abs(a-s)<.15]
        if g:hit.add(g[0])
        else:R['extra'][0]+=1
    R['extra'][1]=len(exp);R['wrongfound']=[len(hit),len(w)];return R
if __name__=='__main__':
    fs=sorted(glob.glob('data/*.wav'))
    with mp.Pool(4) as p:L=p.map(one,[(f,77+i) for i,f in enumerate(fs)],chunksize=1)
    for qe,qx in((.1,.6),(.2,.7),(.3,.8),(.4,.9),(.5,.95)):
        T={}
        for i,(f,O,nt) in enumerate(L):
            for k,v in judge(O,nt,np.random.default_rng(i),qe,qx).items():T.setdefault(k,np.zeros(2));T[k]+=v
        print(f'expect>{qe} extra>{qx}:',f"right accepted {T['ok'][0]/T['ok'][1]:.3f} | wrong key: not accepted {1-T['sub'][0]/T['sub'][1]:.3f}, named {T['wrongfound'][0]/T['wrongfound'][1]:.3f} | missing caught {1-T['miss'][0]/T['miss'][1]:.3f} | false extras per note {T['extra'][0]/T['extra'][1]:.4f}")
    for i,(f,O,nt) in enumerate(L):
        R=judge(O,nt,np.random.default_rng(i),.2,.7);print(f,len(nt),'accepted %.3f'%(R['ok'][0]/R['ok'][1]),'extras %.3f'%(R['extra'][0]/R['extra'][1]))
