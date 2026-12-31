// a piece opened once opens again without internet, with its sound; the library too; a new version is offered
const {launch,serve,ok}=require('./lib.js'),fs=require('fs'),path=require('path'),os=require('os'),http=require('http');
(async()=>{
const DIST=path.join(__dirname,'../dist');let extra='',down=false;
const s=http.createServer((q,r)=>{if(down){r.destroy();return}const n=decodeURIComponent(new URL(q.url,'http://x').pathname).replace(/\/$/,'/index.html');fs.readFile(path.join(DIST,n),(e,b)=>{if(e){r.writeHead(404);r.end();return}if(n=='/index.html')b=Buffer.concat([b,Buffer.from(extra)]);r.writeHead(200,{'content-type':{html:'text/html',js:'text/javascript',json:'application/json'}[n.split('.').pop()]||'application/octet-stream',etag:'"'+b.length+'"'});r.end(q.method=='HEAD'?undefined:b)})}).listen(0);
const u='http://localhost:'+s.address().port+'/',b=await launch(),c=await b.newContext({viewport:{width:1180,height:820}}),p=await c.newPage();
await p.goto(u);await p.waitForFunction(()=>navigator.serviceWorker.controller&&document.querySelector('.lib .card'),null,{timeout:30000});
await p.goto(u+'?p=bach-anh-132');await p.waitForFunction(()=>window.solo?.complete,null,{timeout:60000});await p.waitForTimeout(800);
down=true;await p.reload();await p.waitForFunction(()=>window.solo?.complete,null,{timeout:30000}).then(()=>ok('an opened piece works without internet, with sound',true),()=>ok('an opened piece works without internet, with sound',false));
await p.goto(u);await p.waitForFunction(()=>document.querySelector('.lib .card'),null,{timeout:15000}).then(()=>ok('the library works without internet',true),()=>ok('the library works without internet',false));
await p.goto(u+'?p=no-such-piece');await p.waitForTimeout(800);ok('a piece not opened before says so',(await p.textContent('body')).includes('could not be opened'));
down=false;extra='<!-- newer -->';await p.goto(u+'?p=bach-anh-132');await p.waitForSelector('.upd',{timeout:20000}).then(()=>ok('a new version is offered',true),()=>ok('a new version is offered',false));
await b.close();s.close()})();
