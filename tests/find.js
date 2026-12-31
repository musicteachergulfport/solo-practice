// finding music: the right piece comes first, also with typos; the piece page; choosing; asking
const {open,ok,O}=require('./lib.js');
(async()=>{
const [b,p,u]=await open(null,1180,820);
await p.waitForFunction(()=>window.finder&&finder.ready()==2,null,{timeout:30000});
const T=[['bach minuet d minor ahn 132','Anh. 132'],['menuet in d minor bach','Anh. 132'],['moonlight sonata','Moonlight'],['moonlite sonata','Moonlight'],['fur elise','Für Elise'],['fur elisa','Für Elise'],['chopin nocturne op 9 no 2','Op. 9 No. 2'],['chopin noctune e flat','Op. 9 No. 2'],['claire de lune','Clair de lune'],['debusy clair de lune','Clair de lune'],['turkish march mozart','K. 331'],['mozart sonata k545','K. 545'],['burgmuller arabesque','Arabesque, Op. 100'],['happy farmer','Happy Farmer'],['satie gymnopedie 1','Gymnopédie No. 1'],['entertainer','Entertainer'],['maple leaf','Maple Leaf'],['minuet in g bach','Minuet in G major'],['raindrop prelude','Raindrop'],['chopin prelude e minor','Prelude in E minor'],['clementi sonatina op 36 no 1','Op. 36 No. 1'],['canon in d','Canon in D'],['rachmaninov prelude c sharp minor','C-sharp minor'],['tchaikovsky sweet dreams','Sweet Dreams'],['bach invention 1','Invention No. 1'],['turina danzas andaluzas','Danzas Andaluzas'],['schumann traumerei','Träumerei']];
let bad=[];const ms=await p.evaluate(T=>{const t=performance.now();T.forEach(x=>finder.search(x[0]));return(performance.now()-t)/T.length},T);
for(const[q,w]of T){const r=await p.evaluate(q=>finder.search(q).slice(0,3).map(d=>d.t+' / '+d.who),q);if(!r[0]?.includes(w))bad.push(q+' => '+r.join(' ; '))}
ok('the right piece comes first',!bad.length,`${T.length-bad.length} of ${T.length}, ${ms.toFixed(0)} ms each `+bad.join(' || '));
await p.fill('input','bach minuet d minor ahn 132');await p.waitForTimeout(400);await p.screenshot({path:O+'find-search.png'});
await p.click('.hit');await p.waitForSelector('.card svg, .card .thumb div',{timeout:15000});await p.waitForTimeout(1500);await p.screenshot({path:O+'find-piece.png'});
ok('history names the collection',(await p.textContent('.about')).includes('Anna Magdalena'));
ok('a video is offered',!!await p.$('.vid'));
await p.click('.card .btn');await p.waitForSelector('.ov .paper div',{timeout:15000});await p.waitForTimeout(800);const rows=await p.evaluate(()=>document.querySelector('.ov .paper div').shadowRoot.querySelectorAll('.r').length);ok('the preview shows the whole score in lines',rows>=3,rows+' lines');await p.screenshot({path:O+'find-preview.png'});
await p.keyboard.press('Escape');
await p.evaluate(()=>[...document.querySelectorAll('.card button,.scores button')].find(x=>/^Ask/.test(x.textContent)).click());const href=await p.getAttribute('.askb a','href'),body=decodeURIComponent(href.split('body=')[1]),url=body.match(/https:\/\/claude\S+/)[0];ok('the request carries the piece and the score',/repo=musicteachergulfport%2Fsolo-practice/.test(url)&&decodeURIComponent(url).includes('Anh. 132')&&!url.includes('+'),url.length+' characters');await p.screenshot({path:O+'find-ask.png'});await p.keyboard.press('Escape');
await p.click('.card .go1');await p.waitForFunction(()=>window.solo,null,{timeout:20000});ok('choosing a score opens the practice screen',await p.isVisible('#play'));await p.click('#leave');await p.waitForSelector('.piece',{timeout:15000});ok('back returns to the piece',(await p.textContent('.piece h1')).includes('132'));
await p.goto(u);await p.waitForSelector('.hit');await p.waitForTimeout(500);await p.screenshot({path:O+'find-home.png'});
await p.setViewportSize({width:820,height:1180});await p.screenshot({path:O+'find-home-port.png'});
await b.close()})();
