import glob,numpy as np,json
from feat import *
for i,f in enumerate(sorted(glob.glob('data/*.wav'))):
    b=f[:-9]
    x,nt=load(b,None,0);json.dump(nt.tolist(),open(b+'.clean.json','w'));x.tofile(b+'.clean.f32')
    x,nt=load(b,np.random.default_rng(500+i));json.dump(nt.tolist(),open(b+'.home.json','w'));(x*.05).astype('f4').tofile(b+'.home.f32')
