// Pages, loops by dragging, hands, fingering, panels, on iPad sizes and a small laptop.
const {open,ok,O}=require('./lib.js');
const at=(p,t,end)=>p.evaluate(([t,e])=>solo.at(t,e),[t,end]),st=p=>p.evaluate(()=>({a:solo.S.a,b:solo.S.b,loop:solo.S.loop,rows:solo.G.stack?.rows.map(r=>[r.ws,r.we])}));
const drag=async(p,a,b)=>{await p.mouse.move(...a);await p.mouse.down();await p.mouse.move((a[0]+b[0])/2,(a[1]+b[1])/2,{steps:5});await p.mouse.move(...b,{steps:6});await p.mouse.up();await p.waitForTimeout(300)};
(async()=>{await Promise.all([['land',1180,820],['port',820,1180],['pc',1366,768]].map(async([n,w,h])=>{const[b,p]=await open('bach-anh-132',w,h);await p.waitForTimeout(200);await p.screenshot({path:O+n+'-open.png'});
 let s=await st(p);ok(n+' several lines on the page',s.rows?.length>=2,JSON.stringify(s.rows));
 const over=()=>p.evaluate(()=>[...document.querySelectorAll('button,input')].filter(e=>e.offsetParent).some(e=>{const r=e.getBoundingClientRect();return r.right>innerWidth+1||r.bottom>innerHeight+1||r.left<-1}));ok(n+' every button is on the screen',!await over());
 // a loop from one line into the next: beat 2 of measure 3 to the end of measure 5
 let A=await at(p,7),B=await at(p,15,1);await drag(p,[A[0]+3,A[1]],[B[0]-3,B[1]]);s=await st(p);ok(n+' loop over two lines, to the beat',s.loop&&s.a==7&&s.b==15,[s.a,s.b]);await p.screenshot({path:O+n+'-loop.png'});
 B=await at(p,15,1);let C=await at(p,18,1);await drag(p,[B[0],B[2]],[C[0]-2,C[2]]);s=await st(p);ok(n+' its end handle moves on, the start stays',s.a==7&&s.b==18,[s.a,s.b]);
 A=await at(p,7);C=await at(p,1);await drag(p,[A[0],A[2]],[C[0]+2,C[2]]);s=await st(p);ok(n+' its start handle moves back',s.a==1&&s.b==18,[s.a,s.b]);
 await p.click('[data-loop]');ok(n+' loop button turns it off',!(await st(p)).loop);
 // tapping
 A=await at(p,9);await p.mouse.click(A[0]+30,A[1]);ok(n+' tapping a measure goes there',await p.textContent('#mnum')=='4');
 // wheel: line by line
 await p.mouse.wheel(0,400);await p.waitForTimeout(400);const r2=await st(p);ok(n+' scrolling moves by lines',n=='port'||r2.rows[0][0]>s.rows[0][0]||s.rows.at(-1)[1]==18,JSON.stringify(r2.rows));await p.evaluate(()=>solo.go(0));await p.waitForTimeout(300);
 // hands
 const hb=await p.locator('.hand').nth(1).boundingBox();await p.mouse.click(hb.x+hb.width/2,hb.y+hb.height/2);ok(n+' LH switches the left hand off and fades it',await p.evaluate(()=>solo.S.off.join()=='L'&&!!document.querySelector('#strip .staff.hL.hoff')&&!document.querySelector('#strip .staff.hR.hoff')));await p.mouse.click(hb.x+hb.width/2,hb.y+hb.height/2);
 for(const t of['rhythm','sound','test']){await p.click(`[data-tab=${t}]:visible`);await p.waitForTimeout(250);await p.screenshot({path:O+`${n}-${t}.png`});ok(`${n} ${t} panel fits`,!await over());await p.click(`[data-tab=${t}]:visible`)}
 await p.click('[data-tab=rhythm]:visible');ok(n+' the rhythm section for 3/4 opens first',await p.evaluate(()=>document.querySelector('#rsec [aria-pressed=true]').textContent=='3/4'&&[...document.querySelectorAll('#rgrid button')].filter(b=>b.offsetParent).length==7));await p.click('#rsec [data-f="6/8"]');ok(n+' 6/8 can be looked at, not chosen',await p.evaluate(()=>{const v=[...document.querySelectorAll('#rgrid button')].filter(b=>b.offsetParent);return v.length==6&&v.every(b=>b.disabled)}));await p.click('[data-tab=rhythm]:visible');
 // playing: the way ahead is in sight
 await p.evaluate(()=>{solo.S.bpm=200;solo.S.countIn=0;solo.S.rep=false});await p.click('#play');await p.waitForTimeout(300);await p.screenshot({path:O+n+'-play.png'});let miss=0,turns=0,lk='';for(let i=0;i<(n=="port"?115:70);i++){const q=await p.evaluate(()=>{const r=solo.G.stack.rows,m=solo.G.pm;let e=solo.T.seq;return{k:r.map(o=>o.ws).join(),in:r.some(o=>m>=o.ws&&m<=o.we)}});if(!q.in)miss++;if(q.k!=lk){turns++;lk=q.k}await p.waitForTimeout(100)}const all=await p.evaluate(()=>solo.G.stack.rows.length==solo.G.pg.L.length);ok(n+' the lines turn while playing (or all fit), the cursor stays in sight',!miss&&(turns>1||all),turns+' '+miss);await p.click('#play');await b.close()}));
 const[b,p]=await open('_test',1180,820);ok('fingering is drawn',await p.locator('.fing:visible').count()>=6);await p.click('[data-fing]:visible');ok('fingering can be hidden',await p.locator('.fing:visible').count()==0);
 ok('finger numbers above the right hand, below the left',await p.evaluate(()=>{solo.S.fing=true;document.querySelector('[data-fing]').click();document.querySelector('[data-fing]').click();const s=solo.G.staff;return[...document.querySelectorAll('.fing')].every(e=>{const y=e.getBBox().y;return e.classList.contains('hR')?y<s[0][0]:y>s[1][1]-200})}));await b.close()})().catch(e=>{console.log('FAIL',e.message);process.exit(1)});
