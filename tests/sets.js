// one piece out of a set: search, list, pages found inside old books (the libraries are played by saved answers), and a request for that number only
const {open,ok,O}=require('./lib.js');const zlib=require('zlib');
(async()=>{
const [b,p,u]=await open(null,1180,820);const gz=t=>zlib.gzipSync(Buffer.from(t));
const pages=['Klavierwerke Band IV Inhalt Op. 9 Op. 18 Op. 33 Op. 50 Valses sentimentales Op. 67 Op. 77','Deutsche Tanze Op. 33 1.','mf cresc.','VALSES SENTIMENTAIES. Op.50. 1. p','12. 13. Zart. p'],ix=[];let at=0;for(const t of pages){ix.push([at,at+t.length,0,0]);at+=t.length}
const seen=[];await p.route('https://archive.org/**',r=>{const x=decodeURIComponent(r.request().url());seen.push(x);const j=o=>r.fulfill({json:o,headers:{'access-control-allow-origin':'*'}});
 if(x.includes('advancedsearch'))return j({response:{docs:x.replace(/\+/g,' ').includes('klavierwerke')?[{identifier:'vol4',title:'Klavierwerke = Piano works',volume:'v.4',date:'1928-01-01T00:00:00Z',creator:'Schubert, Franz',imagecount:4},{identifier:'songs',title:'Lieder und Werke',creator:'Schubert, Franz',imagecount:4},{identifier:'other',title:'Album',creator:'Schubert, Camille',imagecount:4}]:[]}});
 if(x.includes('pageindex'))return r.fulfill({body:gz(JSON.stringify(ix)),headers:{'access-control-allow-origin':'*'}});if(x.includes('searchtext'))return r.fulfill({body:gz(pages.join('')),headers:{'access-control-allow-origin':'*'}});
 if(x.includes('/page/'))return r.fulfill({contentType:'image/svg+xml',body:'<svg xmlns="http://www.w3.org/2000/svg" width="600" height="800"><text y="50">page</text></svg>'});return j({result:[]})});
await p.route('https://en.wikipedia.org/**',r=>r.fulfill({json:{query:{pages:[],search:[]}},headers:{'access-control-allow-origin':'*'}}));
await p.waitForFunction(()=>window.finder&&finder.ready()==2,null,{timeout:30000});
await p.fill('input','schubert valse sentimentale 14');await p.waitForTimeout(400);ok('a set says how many pieces it has',(await p.textContent('.list')).includes('34 waltzes'));
await p.click('.hit:has-text("34 waltzes")');await p.waitForSelector('.part');
ok('every number is listed',await p.locator('.part').count()==34);ok('the number typed is marked',(await p.textContent('.part.hot b'))=='Waltz No. 14');
ok('the one we have can be practiced',(await p.getAttribute('.part:nth-child(13) .go1','href'))=='#schubert-d779-13');
await p.waitForSelector('.hunt .card',{timeout:8000});await p.waitForFunction(()=>/^Found in/.test(document.querySelector('.hunt .k').textContent));ok('pages are found inside a collected volume, songs and namesakes left out',await p.locator('.hunt .card').count()==1);
ok('the right page opens, in spite of misread letters',(await p.getAttribute('.hunt .card .src a','href')).endsWith('/vol4/page/n2'),await p.getAttribute('.hunt .card .src a','href'));
await p.click('.hunt .card .btn');await p.waitForSelector('.scans img');ok('earlier pages can be shown',await p.isVisible('text=Show the pages before this'));await p.click('.ovh .go1');
await p.waitForSelector('.pick');const o=p.locator('.pick .nums .btn');ok('it asks which one',await o.count()==34);await o.nth(13).click();await p.waitForSelector('.askb blockquote');
const body=decodeURIComponent((await p.getAttribute('.askb a','href')).split('body=')[1]),q=decodeURIComponent(body.match(/https:\/\/claude\S+/)[0]);
ok('the request names only that waltz and the page',q.includes('Waltz No. 14 from Valses sentimentales, D.779 by Franz Schubert. Only this one, not the whole set. Score to use: https://archive.org/details/vol4/page/n2'),q.split('&q=')[1]);
await p.goto(u+'#burgmuller-op100-2');await p.waitForSelector('.piece header a');ok('a piece leads to its set',/No\. 2 of 25/.test(await p.textContent('.piece header a')));await p.click('.piece header a');await p.waitForSelector('.part');ok('known names are shown',(await p.textContent('.part b')).includes('La candeur'));
await p.setViewportSize({width:390,height:844});ok('on a phone the list comes before the history',await p.evaluate(()=>document.querySelector('.part').getBoundingClientRect().top<document.querySelector('.about').getBoundingClientRect().top));await p.screenshot({path:O+'set-phone.png'});await p.setViewportSize({width:1180,height:820});
await p.goto(u+'#beethoven-op27-2');await p.waitForSelector('.card');ok('nothing is hunted when a score is ready, until asked',!(await p.textContent('.hunt .k')));
await b.close()})();
