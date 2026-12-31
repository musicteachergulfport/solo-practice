import io,json,urllib.request,zipfile,os,concurrent.futures as cf
B='https://storage.googleapis.com/magentadata/datasets/maestro/v3.0.0/'
class R(io.RawIOBase):
    def __init__(s,u):
        s.u=u;s.p=0;s.n=int(urllib.request.urlopen(urllib.request.Request(u,method='HEAD')).headers['content-length']);s.b=b'';s.o=0
    def seekable(s):return True
    def readable(s):return True
    def tell(s):return s.p
    def seek(s,o,w=0):
        s.p=o if w==0 else s.p+o if w==1 else s.n+o;return s.p
    def read(s,k=-1):
        if k<0:k=s.n-s.p
        if not(s.o<=s.p and s.p+k<=s.o+len(s.b)):
            m=max(k,4<<20);r=urllib.request.Request(s.u,headers={'Range':f'bytes={s.p}-{min(s.n,s.p+m)-1}'});s.b=urllib.request.urlopen(r).read();s.o=s.p
        d=s.b[s.p-s.o:s.p-s.o+k];s.p+=len(d);return d
j=json.load(urllib.request.urlopen(B+'maestro-v3.0.0.json'))
import random
random.seed(5);ys=sorted(set(j['year'].values()));pick=[]
ids=[i for i in j['split'] if j['split'][i]=='train']
for y in ys:
    c=[i for i in ids if j['year'][i]==y];random.shuffle(c)
    cl=[i for i in c if any(k in j['canonical_composer'][i] for k in('Haydn','Mozart','Clementi','Beethoven','Scarlatti','Bach','Schubert'))]
    pick+=cl[:5]+[i for i in c if i not in cl][:2]
def get(i):
    z=zipfile.ZipFile(R(B+'maestro-v3.0.0.zip'));a,m=j['audio_filename'][i],j['midi_filename'][i];names={n.split('/',1)[1]:n for n in z.namelist()}
    with z.open(names[a]) as f:d=f.read(44+48000*4*75)
    open(f'train/{i}.part.wav','wb').write(d);open(f'train/{i}.mid','wb').write(z.read(names[m]))
    return i,j['canonical_composer'][i],j['canonical_title'][i],j['year'][i],len(d)
with cf.ThreadPoolExecutor(4) as e:
    for r in e.map(get,pick):print(*r)
