const fs=require('fs'),R=__dirname+'/../../player/';require('vm').runInThisContext(fs.readFileSync(R+'listen.js','utf8'));const M=listenModel(JSON.parse(fs.readFileSync(R+'ear.json')));
const opt=JSON.parse(process.argv[3]||'{}'),kind=process.argv[2];let seed=7;const rnd=()=>{seed=seed*16807%2147483647;return seed/2147483647},gs=()=>Math.sqrt(-2*Math.log(rnd()))*Math.cos(6.283*rnd()),pick=a=>a[Math.floor(rnd()*a.length)];
const cache='rolls/';fs.mkdirSync(cache,{recursive:true});
const tot={},add=(k,a,b=1)=>{(tot[k]??=[0,0]);tot[k][0]+=a;tot[k][1]+=b},lat=[],off=[];let cpu=0,dur=0;
for(const f of fs.readdirSync('data').filter(f=>f.endsWith(kind+'.f32'))){const b=fs.readFileSync('data/'+f),x=new Float32Array(b.buffer,b.byteOffset,b.length/4),nt=JSON.parse(fs.readFileSync('data/'+f.replace('.f32','.json')));
 let fr;const c=cache+f+'.roll';if(fs.existsSync(c)&&!opt.fresh){const q=fs.readFileSync(c),z=new Float32Array(q.buffer.slice(q.byteOffset,q.byteOffset+q.length));fr=[];for(let i=0;i<z.length;i+=128)fr.push(z.subarray(i,i+128))}
 else{fr=[];const t0=process.cpuUsage().user;const e=listenEar(M,22050,(t,p)=>fr.push(Float32Array.from(p)));for(let i=0;i<x.length;i+=256)e.push(x.subarray(i,i+256));cpu+=process.cpuUsage().user-t0;dur+=x.length/22050;const z=new Float32Array(fr.length*128);fr.forEach((p,i)=>z.set(p,i*128));fs.writeFileSync(c,Buffer.from(z.buffer))}
 // a printed score with planted mistakes
 const notes=[],keys=[];nt.forEach(([t,m],i)=>{if(m<24||m>103)return;const near=new Set(nt.filter(q=>Math.abs(q[0]-t)<.3).map(q=>q[1])),j=Math.max(-.09,Math.min(.09,gs()*.03)),k=rnd(),free=a=>a.filter(d=>!near.has(m+d));
  const alt=free([1,-1,2,-2,3,-3,4,-4]);if(k<.08&&alt.length){notes.push({id:notes.length,m:m+pick(alt),t:t+j,k:'sub'});keys.push([t,m]);return}notes.push({id:notes.length,m,t:t+j,k:'ok',real:t});
  const c=free([3,4,5,7,-3,-4,-5,12,-12]);if(k>.96&&c.length)notes.push({id:notes.length,m:m+pick(c),t:t+j,k:'gone'})});
 let now=0;const J=listenJudge(notes,(k,q,i)=>{if(k=='right'&&q.k=='ok'){lat.push(now+M.look*220/22050+.01-q.real);off.push(i.off-(q.real-q.t))}},opt);fr.forEach((p,i)=>{now=i*220/22050;J.frame(now,p)});const d=J.done();
 for(const q of J.all){if(q.k=='ok'){add('right accepted',q.st=='right');add('right called missed',q.st=='missed');add('right not sure',q.st=='unsure')}else add(q.k=='sub'?'wrong key caught':'missing caught',q.st=='missed'),add('mistake accepted as right',q.st=='right')}
 let named=0;for(const h of J.extras){if(keys.some(([t,m])=>m==h.m&&Math.abs(t-h.at)<.15))named++;else add('invented key',1,0)}add('wrong key named',named,keys.length);add('invented key',0,J.all.length)}
for(const k in tot)console.log(k.padEnd(28),(100*tot[k][0]/tot[k][1]).toFixed(1)+'%');
const Q=(a,q)=>a.slice().sort((x,y)=>x-y)[Math.floor(a.length*q)]*1000;console.log('sound to mark, ms: median',Q(lat,.5).toFixed(0),'95%',Q(lat,.95).toFixed(0),'| timing error, ms: 5%',Q(off,.05).toFixed(0),'median',Q(off,.5).toFixed(0),'95%',Q(off,.95).toFixed(0),dur?`| cpu ${(cpu/1e4/dur).toFixed(0)}% of one core`:'');
