/* ?p=<id> opens a piece to practice; without it the page is for finding music */
const pieceId=window.PIECE||new URLSearchParams(location.search).get('p');
/* pieces are stored compressed; where the browser cannot unpack them itself, it says so */
const readPiece=async id=>{const r=await fetch(`pieces/${id}.json.gz`);if(!r.ok)throw Error('no piece '+id);let b=await r.arrayBuffer();const u=new Uint8Array(b);
 if(u[0]==31&&u[1]==139){if(!window.DecompressionStream)throw Error('This browser is too old. Update it to open the music.');b=await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()}return JSON.parse(new TextDecoder().decode(b))};
if('serviceWorker'in navigator&&location.protocol!='file:')navigator.serviceWorker.addEventListener('message',e=>{if(e.data=='new version')window.newVersion=true}); // heard even before the piece is there
if(pieceId)readPiece(pieceId).then(practice).catch(e=>{console.error(e);const p=document.createElement('p');p.style.cssText='padding:40px;font-size:20px';p.innerHTML='This piece could not be opened. <a href="./" style="color:inherit">Back to finding music</a>';document.body.append(p)});else find();
if('serviceWorker'in navigator&&location.protocol!='file:'&&!window.PIECE)addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}));
