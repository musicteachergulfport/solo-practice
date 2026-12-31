/* ?p=<id> opens a piece to practice; without it the page is for finding music */
const pieceId=window.PIECE||new URLSearchParams(location.search).get('p');
const readPiece=async id=>{const r=await fetch(`pieces/${id}.json`);if(!r.ok)throw Error('no piece '+id);return r.json()};
if(pieceId)readPiece(pieceId).then(practice).catch(e=>{console.error(e);document.body.append('This piece could not be opened.')});
