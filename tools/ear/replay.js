// Judges shared recordings again with the present engine: node tools/ear/replay.js <folder with check-*.wav and check-*.txt> ['{"sure":0.99}' ...]
// Each option set is tried on every take, so a changed threshold can be compared on real playing. Keep the recordings out of the repository.
const fs=require('fs'),path=require('path'),R=__dirname+'/../../player/';require('vm').runInThisContext(fs.readFileSync(R+'listen.js','utf8'));const M=listenModel(JSON.parse(fs.readFileSync(R+'ear.json')));
const dir=process.argv[2],V=process.argv.slice(3).map(JSON.parse);if(!V.length)V.push({});
for(const f of fs.readdirSync(dir).filter(f=>f.endsWith('.txt'))){const J=JSON.parse(fs.readFileSync(path.join(dir,f)));if(J.recStart==null)continue;
 // the two files of a take carry the same name; an upload may put its own code in front
 const w=fs.readdirSync(dir).find(g=>g.endsWith('.wav')&&g.replace(/^[0-9a-f]{8}-/,'').slice(0,-4)==f.replace(/^[0-9a-f]{8}-/,'').slice(0,-4));if(!w)continue;
 const b=fs.readFileSync(path.join(dir,w)).subarray(44),x=new Float32Array(b.length>>1);for(let i=0;i<x.length;i++)x[i]=b.readInt16LE(i*2)/32768;
 const s=60/J.bpm,t0=J.start-J.offset-J.recStart,fr=[];listenEar(M,J.rate,(t,P)=>fr.push([t,P.slice()])).push(x);
 for(const o of V){const n=J.notes.map((q,id)=>({id,m:q[0],q:q[1],t:t0+(q[1]-J.from)*s})),j=listenJudge(n,()=>{},{shift:J.used,learn:false,from:t0+J.used-Math.min(.3,.45*s),...o});for(const[t,P]of fr)j.frame(t,P);const r=j.done(),B=h=>(J.from+(h.at-t0-J.used)/s).toFixed(1);
  console.log(`${f} ${JSON.stringify(o)}: ${r.right} right, ${r.missed} missed, ${r.unsure} not sure\n  not right (key@quarter note): ${j.all.filter(q=>q.st!='right').map(q=>q.m+'@'+q.q+' '+q.st).join(', ')||'none'}\n  other keys: ${j.extras.map(h=>h.m+'@'+B(h)).join(', ')||'none'}`)}}
