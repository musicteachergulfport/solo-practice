/* Listening to a real piano. Two plain parts, used by the page and by tests/listen.js alike:
   listenEar   sound in, "was this key just struck?" out: a probability for every key, 100 times a second, about 70 ms behind the sound.
               Runs in a Worker. Its small neural model (player/ear.json) was trained by tools/ear/ on recordings of concert pianos.
   listenJudge compares those with the printed notes: right, early, late, missed, another key, or not sure. */
function listenEar(M,rate,emit){
 const SR=22050,HOP=220,LO=24,HI=104,BINS=(129-20)*3,KEEP=32;
 // sound at the device's rate -> 22050 Hz
 const step=rate/SR,HALF=Math.ceil(16*step),PH=128,cut=.97/Math.max(1,step),tab=[];
 for(let p=0;p<=PH;p++){const h=new Float32Array(2*HALF);let s=0;for(let i=0;i<2*HALF;i++){const x=i-HALF+1-p/PH,w=Math.abs(x)<HALF?.5+.5*Math.cos(Math.PI*x/HALF):0;h[i]=(x?Math.sin(Math.PI*x*cut)/(Math.PI*x):cut)*w;s+=h[i]}for(let i=0;i<h.length;i++)h[i]/=s;tab.push(h)}
 let inp=new Float32Array(2*HALF),pos=HALF-1; // unread input, and where the next output sample falls in it
 const L=4096,ring=new Float32Array(L);let n=0,frames=0;
 // spectra: long windows for low notes, short for high ones, each weighted towards the newest sound
 const fq=k=>440*2**((20+k/3-69)/12),sizes=[[4096,0,340],[2048,340,1300],[1024,1300,1e9]].map(([N,a,b])=>{
  const w=new Float32Array(N),A=Math.floor(N*.78);let s=0;for(let i=0;i<N;i++){w[i]=i<A?.5-.5*Math.cos(Math.PI*i/A):.5+.5*Math.cos(Math.PI*(i-A)/(N-A));s+=w[i]}for(let i=0;i<N;i++)w[i]*=2/s;
  const bins=[];for(let k=0;k<BINS;k++){const f=fq(k);if(f>=a&&f<b&&f<SR/2-60){const q=f*2*N/SR;bins.push([k,Math.floor(q),q%1])}}
  const P=2*N,cos=new Float32Array(P/2),sin=new Float32Array(P/2),rev=new Uint32Array(P),bits=Math.log2(P);for(let i=0;i<P/2;i++){cos[i]=Math.cos(2*Math.PI*i/P);sin[i]=Math.sin(2*Math.PI*i/P)}for(let i=0;i<P;i++){let r=0;for(let b=0;b<bits;b++)r=r<<1|i>>b&1;rev[i]=r}
  return{N,P,w,bins,cos,sin,rev,re:new Float32Array(P),im:new Float32Array(P)}});
 const fft=z=>{const{P,re,im,cos,sin}=z;for(let s=2;s<=P;s*=2){const h=s/2,q=P/s;for(let i=0;i<P;i+=s)for(let j=0,k=0;j<h;j++,k+=q){const a=i+j,b=a+h,c=cos[k],d=sin[k],x=re[b]*c+im[b]*d,y=im[b]*c-re[b]*d;re[b]=re[a]-x;im[b]=im[a]-y;re[a]+=x;im[a]+=y}}};
 const S=Array.from({length:KEEP},()=>new Float32Array(BINS)),lg=Array.from({length:M.off.length},()=>new Float32Array(BINS+180));
 // how loud this piano is here: the level of its louder moments, following at once when it gets louder
 const loud=[];let level=M.floor||2e-4;const recent=[];
 const D=M.D,W=M.W,B=M.B,x=new Float32Array(D[0]),h1=new Float32Array(D[1]),h2=new Float32Array(D[2]),out=new Float32Array(128);
 const dense=(i,o,w,b)=>{o.set(b);const n=o.length;for(let r=0,q=0;r<i.length;r++,q+=n){const v=i[r];if(v)for(let c=0;c<n;c++)o[c]+=v*w[q+c]}};
 function frame(){
  const s=S[frames%KEEP];s.fill(0);
  for(const z of sizes){const{N,P,w,re,im,rev}=z;im.fill(0);re.fill(0);for(let i=0;i<N;i++)re[rev[i]]=ring[(n-N+i+L*2)%L]*w[i];fft(z);for(const[k,i,u]of z.bins)s[k]=Math.hypot(re[i],im[i])*(1-u)+Math.hypot(re[i+1],im[i+1])*u}
  let mx=0;for(let k=0;k<BINS;k++)if(s[k]>mx)mx=s[k];recent.push(mx);if(recent.length>12)recent.shift();loud.push(mx);if(loud.length>1500)loud.shift();
  if(frames%10==0){const q=loud.slice().sort((a,b)=>a-b);level=Math.max(M.floor||2e-4,q[Math.floor(q.length*.95)])}
  const ref=Math.max(level,.8*Math.max(...recent)),t=frames-M.look;frames++;if(t<0)return;
  M.off.forEach((d,j)=>{const f=t+d,g=lg[j];g.fill(0);if(f<0)return;const q=S[f%KEEP];let a=0,b=Math.log1p(200*q[0]/ref);for(let k=0;k<BINS;k++){const c=k+1<BINS?Math.log1p(200*q[k+1]/ref):0;g[k+60]=Math.max(a,b,c);a=b;b=c}});
  const K=M.ko.length;out.fill(0);
  for(let m=LO;m<HI;m++){const k=60+(m-20)*3;let i=0;for(let j=0;j<lg.length;j++){const g=lg[j];for(let c=0;c<K;c++,i++)x[i]=(g[k+M.ko[c]]-M.mu[i])/M.sg[i]}
   const z=(m-60)/24;x[i]=(z-M.mu[i])/M.sg[i];i++;x[i]=(z*z-M.mu[i])/M.sg[i];
   dense(x,h1,W[0],B[0]);for(let c=0;c<D[1];c++)if(h1[c]<0)h1[c]=0;dense(h1,h2,W[1],B[1]);let y=B[2][0];for(let c=0;c<D[2];c++)if(h2[c]>0)y+=h2[c]*W[2][c];out[m]=1/(1+Math.exp(-y))}
  emit(t*HOP/SR,out,mx/ref)}
 return{push(a){const q=new Float32Array(inp.length+a.length);q.set(inp);q.set(a,inp.length);
  while(pos+HALF<q.length){const i=Math.floor(pos),h=tab[Math.round((pos-i)*PH)];let y=0;for(let j=0,o=i-HALF+1;j<h.length;j++)y+=q[o+j]*h[j];ring[n%L]=y;n++;if(n%HOP==0)frame();pos+=step}
  const cutAt=Math.max(0,Math.floor(pos)-HALF+1);inp=q.slice(cutAt);pos-=cutAt}}}

/* notes: [{id,m,t}] in seconds on the same clock as the ear. say(kind,note,info) is called as soon as something is certain:
   'right' {at,off} | 'missed' | 'unsure' | 'extra' {m,at,for} . done() gives the totals. */
function listenJudge(notes,say,o={}){
 const YES=o.yes??.25,NO=o.no??.1,EX=o.extra??.9,SURE=o.sure??.988,WIN=o.win??.18,LOOK=.075,FROM=o.from??-1e9,HOLD=o.hold??.06,TO=o.to??1e9,GO=o.go??.15,FAINT=o.faint??.13,STAND=o.stand??.9,LATE=o.late??.6,EARLY=o.early??.3;let shift=o.shift||0,lag=0; // shift: the constant delay of this device and player. lag: how far behind (or ahead of) the beat the player is now; the listener goes along
 const clampTo=v=>Math.max(-EARLY,Math.min(LATE,v)),by={},all=notes.map(q=>({...q,p:0,at:0,st:''})).sort((a,b)=>a.t-b.t),offs=[],extras=[],held=[];all.forEach(q=>(by[q.m]??=[]).push(q));
 for(const m in by)by[m].forEach((q,i,a)=>{q.a=Math.min(WIN,i?(q.t-a[i-1].t)/2:9);q.b=Math.min(WIN,i<a.length-1?(a[i+1].t-q.t)/2:9)});
 const hist=[],prev=[new Float32Array(128),new Float32Array(128)],last={};let next=0;
 // an inner note of a chord is often masked by the others: a fainter sign of it is enough when its neighbours are clear
 const verdict=q=>q.hit||(!q.sub&&q.p>=FAINT&&all.some(z=>z!=q&&z.st=='right'&&z.p>.9&&Math.abs(z.t-q.t)<.03))?'right':q.sub||q.p<NO?'missed':'unsure';
 const due=q=>q.t+shift+lag,settle=(q,k)=>{q.st=k;say(k,q,k=='right'?{at:q.at,off:q.at-q.t-shift}:{})};
 return{all,extras,shift:()=>shift,
  frame(t,P){
   if(t<FROM)return;hist.push([t,Float32Array.from(P)]);if(hist.length>40)hist.shift();
   for(const m in by)for(const q of by[m]){const d=t-due(q);if(d<-q.a||d>=q.b||q.moved)continue;
    if(P[m]>q.p){q.p=P[m];q.at=t}
    if(!q.st&&P[m]>=(q.sub?.97:YES))q.hit=true; // sub: another key was struck in its place
    if(q.hit&&!q.st&&(P[m]<q.p||q.p>.9)){settle(q,'right');lag=clampTo(lag+GO*(q.at-due(q)));offs.push(q.at-q.t);if(o.learn!==false&&offs.length>=6){const s=offs.slice(-24).sort((a,b)=>a-b);shift+=.25*(Math.max(-.12,Math.min(.25,s[s.length>>1]))-shift)}}}
   // a clear key that is not printed near here
   const one=prev[1],two=prev[0],at=t-220/22050;
   for(let m=24;m<104;m++)if(one[m]>STAND&&one[m]>=two[m]&&one[m]>P[m]&&!(at-last[m]<.12)&&!o.skip?.(m,at)&&!(by[m]||[]).some(q=>!q.moved&&Math.abs(at-due(q))<WIN+.05)){last[m]=at;held.push({m,at,p:one[m]})}
   prev[0]=one;prev[1]=Float32Array.from(P);
   for(;next<all.length&&t>due(all[next])+WIN+LOOK;next++);
   for(const q of all){if(due(q)>t)break;if(!q.st&&t>=due(q)+q.b)settle(q,verdict(q))}
   // it counts as a wrong key when it stands in for a missing neighbour, or is beyond doubt and not just an overtone
   for(let i=held.length-1;i>=0;i--){const h=held[i];if(all.some(q=>q.m==h.m&&q.st=='right'&&Math.abs(q.at-h.at)<.12)){held.splice(i,1);continue} // already counted
    // the right key, but well off the beat: it counts as right (late or early), and so do its chord neighbours heard with it
    let mv=all.filter(q=>q.m==h.m&&q.st!='right'&&!q.sub&&h.at-q.t-shift>-EARLY&&h.at-q.t-shift<LATE&&h.p>EX).sort((a,b)=>Math.abs(h.at-due(a))-Math.abs(h.at-due(b)))[0];
    // unless notes that fit the player's present place were struck at that very moment: then it is only their sound
    if(mv&&Math.abs(h.at-due(mv))>.22&&all.some(q=>q.st=='right'&&q.t!=mv.t&&Math.abs(q.at-h.at)<.06&&Math.abs(h.at-due(q))<.12))mv=null;
    if(!mv&&h.at-shift>TO){held.splice(i,1);continue}
    if(mv&&t-h.at<=.06)continue; // its chord neighbours may come a moment later
    if(mv){held.splice(i,1);const off=h.at-mv.t-shift;for(const q of all){if(Math.abs(q.t-mv.t)>.03||q.st=='right')continue;let p=q==mv?h.p:0,at=h.at;if(q!=mv)for(const[u,R]of hist)if(Math.abs(u-h.at)<.1&&R[q.m]>p){p=R[q.m];at=u}if(p>=YES){q.moved=true;q.p=p;q.at=at;settle(q,'right')}}lag=clampTo(off);
     // whatever has not been played yet gets its chance at the new place
     for(const q of all)if(q.t>mv.t+.03&&q.st!='right'&&due(q)+q.b>t){q.st='';q.p=0}continue}
    const near=all.filter(q=>Math.abs((q.moved?q.at:due(q))-h.at)<WIN+.03),close=(a,b)=>Math.abs(a.m-h.m)-Math.abs(b.m-h.m),
     // "heard" may be only the overtone of a lower key struck with it: a clear wrong key beside it settles that
     ghost=q=>h.p>SURE&&q.p<(o.ghost??.98)&&Math.abs(q.m-h.m)<=4&&all.some(z=>[12,19,24].includes(q.m-z.m)&&Math.abs(z.t-q.t)<.03&&z.p>=YES),
     f=near.filter(q=>q.st!='right'&&q.p<YES&&Math.abs(q.m-h.m)<=5).sort(close)[0]||near.filter(ghost).sort(close)[0],
     tone=near.some(q=>q.p>=Math.min(YES,FAINT)&&[12,19,24,28,31,-12].includes(h.m-q.m));
    if(f&&(f.st||t-h.at>HOLD)||(!f&&h.p>SURE&&!tone&&t-h.at>HOLD)){held.splice(i,1);
     // a printed key in its own place is never a wrong key, even when that note was counted already; an ornament (len) strikes it several times
     if(all.some(q=>{const d=h.at-q.t-shift;return q.m==h.m&&((d>-WIN-.05&&d<WIN+.05+(q.len||0))||Math.abs(h.at-due(q))<WIN+.05)}))continue;
     extras.push(h);if(f){f.sub=true;if(f.p>=YES){f.hit=false;f.p=0;settle(f,'missed')}}say('extra',f||null,{m:h.m,at:h.at,for:f?.id})}else if(t-h.at>.5)held.splice(i,1)}},
  done(end=1e9){for(let i=all.length-1;i>=0;i--)if(!all[i].st&&due(all[i])>end)all.splice(i,1);for(const q of all)if(!q.st)settle(q,verdict(q));const c=k=>all.filter(q=>q.st==k).length;return{right:c('right'),missed:c('missed'),unsure:c('unsure'),extra:extras.length,total:all.length,shift}}}}
/* unpacks player/ear.json */
function listenModel(J){const s=atob(J.data),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);const q=new Int16Array(u.buffer),D=J.D,n=[D[0]*D[1],D[1]*D[2],D[2],D[1],D[2],1,D[0],D[0]];let p=0;
 const a=n.map((k,i)=>{const o=new Float32Array(k);for(let j=0;j<k;j++)o[j]=q[p++]*J.scale[i];return o});return{off:J.off,look:J.look,ko:J.ko,D,W:a.slice(0,3),B:a.slice(3,6),mu:a[6],sg:a[7]}}
