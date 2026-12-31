import numpy as np,struct,os
SR=22050;HOP=220;NP=88
def midi(path):
    b=open(path,'rb').read();n,div=struct.unpack('>HH',b[10:14]);p=14;ev=[]
    for _ in range(n):
        L=struct.unpack('>I',b[p+4:p+8])[0];q=p+8;e=q+L;p=e;t=0;st=0
        while q<e:
            d=0
            while True:
                c=b[q];q+=1;d=d<<7|c&127
                if c<128:break
            t+=d
            if b[q]&128:st=b[q];q+=1
            if st==255:
                k=b[q];q+=1;l=0
                while True:
                    c=b[q];q+=1;l=l<<7|c&127
                    if c<128:break
                if k==81:ev.append((t,'T',int.from_bytes(b[q:q+l],'big'),0))
                q+=l
            elif st in(240,247):
                l=b[q];q+=1+l
            elif st>>4 in(12,13):q+=1
            else:
                if st>>4==9 and b[q+1]:ev.append((t,'N',b[q],b[q+1]))
                q+=2
    ev.sort(key=lambda x:(x[0],x[1]!='T'));o=[];tm=0;lt=0;us=500000
    for t,k,a,v in ev:
        tm+=(t-lt)*us/1e6/div;lt=t
        if k=='T':us=a
        else:o.append((tm,a,v))
    return np.array(o)
def wav(path):
    b=open(path,'rb').read();i=12
    while b[i:i+4]!=b'data':
        if b[i:i+4]==b'fmt ':ch,sr=struct.unpack('<HI',b[i+10:i+16])
        i+=8+struct.unpack('<I',b[i+4:i+8])[0]
    d=np.frombuffer(b[i+8:i+8+(len(b)-i-8)//(2*ch)*2*ch],'<i2').reshape(-1,ch).mean(1)/32768
    return d.astype('f4'),sr
def resamp(x,r): # read x at step r, with low-pass first
    n=len(x);X=np.fft.rfft(x);f=np.arange(len(X))/n;X[f>.5/max(r,1)*.97]=0;x=np.fft.irfft(X,n);t=np.arange(int((n-2)/r))*r;i=t.astype(int);u=t-i
    a,b,c,d=x[np.maximum(i-1,0)],x[i],x[i+1],x[np.minimum(i+2,n-1)] # cubic
    return (b+.5*u*(c-a+u*(2*a-5*b+4*c-d+u*(3*(b-c)+d-a)))).astype('f4')
def win(N,pk=.78):
    a=int(N*pk);return np.concatenate([.5-.5*np.cos(np.pi*np.arange(a)/a),.5+.5*np.cos(np.pi*np.arange(N-a)/(N-a))])
BINS=(129-20)*3;FQ=440*2**((20+np.arange(BINS)/3-69)/12)
SIZES=[(4096,0,340),(2048,340,1300),(1024,1300,1e9)]
def spec(x,tune=0.):
    T=len(x)//HOP;S=np.zeros((T,BINS),'f4');fq=FQ*2**(tune/12)
    for N,lo,hi in SIZES:
        k=np.where((FQ>=lo)&(FQ<hi)&(FQ<SR/2-60))[0];w=win(N);w=w/w.sum()*2;y=np.concatenate([np.zeros(N,'f4'),x]);P=N*2;b=fq[k]*P/SR;i=b.astype(int);u=(b-i).astype('f4')
        for s in range(0,T,1000):
            t=np.arange(s,min(T,s+1000));F=np.lib.stride_tricks.sliding_window_view(y,N)[(t+1)*HOP]*w;M=np.abs(np.fft.rfft(F,P)).astype('f4');S[t[:,None],k]=M[:,i]*(1-u)+M[:,i+1]*u
    return S
OFF=[-10,-6,-3,-1,1,3,5,7];LOOK=7
H=[round(36*np.log2(h)) for h in range(1,9)];SIDE=[h+s for h in H[:4] for s in(-3,3)];SUB=[-36,-57,21]
KO=np.array(H+SIDE+SUB)
def pooled(S,ref):
    L=np.log1p(200*S/ref);P=L.copy();P[:,1:]=np.maximum(P[:,1:],L[:,:-1]);P[:,:-1]=np.maximum(P[:,:-1],L[:,1:]);return np.pad(P,((12,12),(60,120)))
def feats(P,t,m): # t frame, m midi
    k=60+(m-20)*3;X=P[(t[:,None]+12+np.array(OFF))[:,:,None],(k[:,None]+KO)[:,None,:]].reshape(len(t),-1)
    z=(m-60)/24.;return np.concatenate([X,z[:,None],(z*z)[:,None]],1).astype('f4')
def degrade(x,r):
    n=len(x)
    if r.random()<.7: # a room
        rt=r.uniform(.15,.6);L=int(SR*rt);h=r.normal(size=L)*np.exp(-6.9*np.arange(L)/L)*(np.arange(L)>SR*.004);h*=r.uniform(.15,.8)/np.sqrt((h*h).sum());h[0]=1;M=n+L;x=np.fft.irfft(np.fft.rfft(x,M)*np.fft.rfft(h,M),M)[:n]
    X=np.fft.rfft(x);f=np.fft.rfftfreq(n,1/SR)+1;lf=np.log2(f/50)/8*7 # tone of the piano, room and microphone
    g=np.interp(lf,np.arange(9),r.normal(0,4,9));hp=r.uniform(20,160);X*=10**(g/20)/np.sqrt(1+(hp/f)**4);x=np.fft.irfft(X,n)
    s=np.sqrt((x*x).mean());N=np.fft.rfft(r.normal(size=n))/np.sqrt(f)**r.uniform(0,1.6);e=np.fft.irfft(N,n);e*=s*10**(-r.uniform(18,50)/20)/np.sqrt((e*e).mean());return (x+e).astype('f4')
def load(base,r=None,cents=None):
    x,sr=wav(base+'.part.wav');nt=midi(base+'.mid');c=0 if r is None else r.uniform(-12,12);
    if cents is not None:c=cents
    q=2**(c/1200);x=resamp(x,sr/SR*q);nt[:,0]/=q
    if r is not None and r.random()<.75:x=degrade(x,r)
    return x,nt[nt[:,0]<len(x)/SR-.4]
def ref(S):return np.percentile(S.max(1),95)
