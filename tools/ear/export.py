import numpy as np,json,base64,sys
from feat import OFF,LOOK,KO
z=np.load(sys.argv[1]);w=np.concatenate([z[k].ravel() for k in('W0','W1','W2','B0','B1','B2','mu','sg')]).astype('<f4')
q=[];sc=[]
for k in('W0','W1','W2','B0','B1','B2','mu','sg'):
    a=z[k].ravel();s=float(np.abs(a).max()/32767);sc.append(s);q.append(np.round(a/s).astype('<i2'))
json.dump(dict(off=[int(x) for x in OFF],look=LOOK,ko=[int(x) for x in KO],D=[154,96,48,1],scale=sc,data=base64.b64encode(np.concatenate(q).tobytes()).decode()),open(sys.argv[2],'w'),separators=(',',':'))
