/* ?p=<id> opens a piece to practice; without it the page is for finding music */
const pieceId=window.PIECE||new URLSearchParams(location.search).get('p');
/* pieces are stored compressed; where the browser cannot unpack them itself, it says so */
const readPiece=async id=>{const r=await fetch(`pieces/${id}.json.gz`);if(!r.ok)throw Error('no piece '+id);let b=await r.arrayBuffer();const u=new Uint8Array(b);
 if(u[0]==31&&u[1]==139){if(!window.DecompressionStream)throw Error('This browser is too old. Update it to open the music.');b=await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()}const d=JSON.parse(new TextDecoder().decode(b));
 // music signs inside a line of text use a font that devices do not have: write them with ordinary characters
 d.svg=d.svg.replace(/<tspan font-family="Leipzig"([^>]*)>([^<]*)</g,(m,a,t)=>{let dyn=false;const o=[...t].map(c=>{const n=c.codePointAt(0).toString(16);if(SIGN[n]!=null){if(n<'e530'&&n>'e51f')dyn=true;return SIGN[n]}return c>='\ue000'&&c<='\uf8ff'?'':c}).join('').replace(' .','.');return`<tspan font-size="${/^[♩♪]/.test(o)?560:405}px"${dyn?' font-style="italic" font-weight="bold"':''}>${o}<`});return d};
const SIGN={eca2:'whole note',eca3:'half note',eca5:'♩',eca7:'♪',eca9:'sixteenth note',ecb7:'.',e260:'♭',e261:'♮',e262:'♯',e520:'p',e521:'m',e522:'f',e523:'r',e524:'s',e525:'z',e526:'n',e52a:'ppp',e52b:'pp',e52c:'mp',e52d:'mf',e52e:'pf',e52f:'ff',e530:'fff',ea64:'♭',ea65:'♮',ea66:'♯'};
if('serviceWorker'in navigator&&location.protocol!='file:')navigator.serviceWorker.addEventListener('message',e=>{if(e.data=='new version')window.newVersion=true}); // heard even before the piece is there
if(pieceId)readPiece(pieceId).then(practice).catch(e=>{console.error(e);const p=document.createElement('p');p.style.cssText='padding:40px;font-size:20px';p.innerHTML='This piece could not be opened. <a href="./" style="color:inherit">Back to finding music</a>';document.body.append(p)});else find();
if('serviceWorker'in navigator&&location.protocol!='file:'&&!window.PIECE)addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}));
