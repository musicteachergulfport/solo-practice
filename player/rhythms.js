/* World rhythms, in three sections by meter. In 4/4 one bar is 16 steps (four quarter notes). x strong, o medium, - soft, . rest.
   Each part is one instrument that can be switched off; g is its level in dB, p its place left to right. */
const RHYTHMS=[
{id:'bossa',trim:2.5,name:'Bossa nova',from:'Brazil',parts:[
 {n:'Shaker',g:-9,p:.35,l:{shakeDown:'x...o...x...o...',shakeUp:'..-...o...-...o.'}},
 {n:'Clave',g:-9,p:-.3,l:{wood:'x..x..x...x..x..'}},
 {n:'Drum',g:-1,p:0,l:{frameLow:'........x.......',frameMute:'o......-.......-'}},
 {n:'Congas',g:-6,p:-.15,l:{congaMute:'-.-...-.-.-...-.',conga:'....o.........oo'}}]},
{id:'samba',trim:0.5,name:'Samba',from:'Brazil',parts:[
 {n:'Tambourine',g:-11,p:.35,l:{tamb:'x..oo..ox..oo..o',shakeUp:'.--..--..--..--.'}},
 {n:'Wood',g:-11,p:-.35,l:{wood:'x.x.x.xx.x.x.xx.'}},
 {n:'Low drum',g:0,p:0,l:{frameMute:'o.......o.......',frameLow:'....x.......x..-'}},
 {n:'Agogo',g:-14,p:.2,l:{agogoHi:'x.x.....x...x...',agogoLo:'....o.o...o...o.'}}]},
{id:'salsa',name:'Salsa',from:'Cuba',parts:[
 {n:'Clave',g:-8,p:-.35,l:{clave:'x..x..x...x.x...'}},
 {n:'Congas',g:-3,p:0,l:{congaMute:'--.---..--.---..',quintoMute:'..x.......x.....',conga:'......ox......ox',tumba:'...........o....'}},
 {n:'Cowbell',g:-14,p:.3,l:{bell:'x...x...x...x...',bellMute:'..o...oo..o...oo'}},
 {n:'Maracas',g:-12,p:.4,l:{shakeDown:'x...x...x...x...',shakeUp:'..o...o...o...o.'}}]},
{id:'chacha',trim:1,name:'Cha-cha',from:'Cuba',parts:[
 {n:'Guiro',g:-10,p:.35,l:{guiroLong:'x.......x.......',guiroShort:'....o.o.....o.o.'}},
 {n:'Congas',g:-3,p:-.1,l:{congaMute:'-.-...-.-.-.....',quintoMute:'....x...........',conga:'............x.x.'}},
 {n:'Cowbell',g:-14,p:.2,l:{bell:'x...o...x...o...'}},
 {n:'Bongos',g:-9,p:-.35,l:{bongoHi:'x.-.o.-.x.-...-.',bongoLo:'............o...'}}]},
{id:'rumba',trim:2,name:'Rumba flamenca',from:'Spain',parts:[
 {n:'Cajon',g:-1,p:0,l:{cajonLow:'x.....o.x.......',cajonSlap:'...x-.-...-.x.-.'}},
 {n:'Hand claps',g:-9,p:.35,l:{clap:'....x.......x..o'}},
 {n:'Shaker',g:-13,p:-.35,l:{shakeDown:'x...x...x...x...',shakeUp:'..o...o...o...o.'}}]},
{id:'reggae',trim:4,name:'Reggae',from:'Jamaica',parts:[
 {n:'Drum',g:0,p:0,l:{cajonLow:'........x.......',cajonSlap:'........o.......'}},
 {n:'Shaker',g:-10,p:.35,l:{shakeDown:'x...x...x...x...',shakeUp:'..o...o...o...o.'}},
 {n:'Bongos',g:-7,p:-.3,l:{bongoHi:'..-...o...-.....',bongoLo:'............-.o.'}},
 {n:'Wood',g:-13,p:.15,l:{wood:'....o.......o...'}}]},
{id:'calypso',trim:1,name:'Calypso',from:'Trinidad',parts:[
 {n:'Low drum',g:-1,p:0,l:{frameMute:'x...o...x...o...'}},
 {n:'Congas',g:-4,p:-.2,l:{conga:'...o..x....o..x.',congaMute:'--..--..--..--..'}},
 {n:'Cowbell',g:-14,p:.3,l:{bellMute:'x.-xo.-.x.-xo.-.'}},
 {n:'Shaker',g:-11,p:.4,l:{shakeDown:'o...o...o...o...',shakeUp:'..x...x...x...x.'}}]},
{id:'cumbia',name:'Cumbia',from:'Colombia',parts:[
 {n:'Guiro',g:-10,p:.35,l:{guiroLong:'x...x...x...x...',guiroShort:'..oo..oo..oo..oo'}},
 {n:'Low drum',g:-1,p:0,l:{frameLow:'x.......x.......',wood:'....-.-.....-.-.'}},
 {n:'Offbeat drum',g:-5,p:-.3,l:{bongoMute:'..x...x...x...x.'}},
 {n:'Congas',g:-6,p:.1,l:{conga:'......-o......xo',congaMute:'-..-..........-.'}}]},
{id:'tango',trim:4,name:'Tango',from:'Argentina',parts:[
 {n:'Drum',g:0,p:0,l:{frameMute:'x.....o.o...o...'}},
 {n:'Cajon',g:-8,p:-.25,l:{cajonSlap:'....-.......-.oo'}},
 {n:'Wood',g:-13,p:.3,l:{wood:'x.....x.x...x...'}}]},
{id:'baiao',trim:3,name:'Baião',from:'Brazil, northeast',parts:[
 {n:'Low drum',g:0,p:0,l:{frameLow:'x...............',frameMute:'...x....o..o....',cajonSlap:'......-.......-.'}},
 {n:'Triangle',g:-17,p:.35,l:{triMute:'o-..o-..o-..o-..',triOpen:'..x...x...x...x.'}},
 {n:'Agogo',g:-15,p:-.35,l:{agogoHi:'x..x....x..x....',agogoLo:'......o.......o.'}},
 {n:'Shaker',g:-13,p:.2,l:{shakeDown:'o.-.o.-.o.-.o.-.'}}]},
{id:'westafrica',trim:-1.5,name:'West African',from:'Guinea and Mali',parts:[
 {n:'Djembe',g:-4,p:-.1,l:{djembe:'x..-x.oo-..-x.o.',tek:'...o.......o....'}},
 {n:'Bass drum',g:0,p:.1,l:{frameLow:'x.....x.....x...',frameMute:'..-.......o.....'}},
 {n:'Bell',g:-14,p:.35,l:{bellMute:'x.oo.o.ox.oo.o.o'}},
 {n:'Shekere',g:-12,p:-.35,l:{cabasa:'x...o...x...o...'}}]},
{id:'maqsum',name:'Maqsum',from:'Middle East',parts:[
 {n:'Darbuka',g:-1,p:0,l:{doum:'x.......x.......',tek:'..x...x.....x...',ka:'...-.-....-.-.--'}},
 {n:'Tambourine',g:-12,p:.35,l:{tamb:'o.-.o.-.o.-.o.-.'}},
 {n:'Frame drum',g:-6,p:-.3,l:{frameMute:'o.......o.......',frameHi:'......-.....o...'}}]},

/* 3/4: one bar is 12 steps, three quarter notes */
{id:'waltz',trim:2.5,m:'3/4',name:'Viennese waltz',from:'Austria',parts:[
 {n:'Low drum',g:0,p:0,l:{frameLow:'x...........'}},
 {n:'Snap',g:-9,p:.3,l:{clap:'....o...-...'}},
 {n:'Triangle',g:-20,p:-.35,l:{triMute:'....-...-...',triOpen:'x...........'}}]},
{id:'mazurka',trim:3,m:'3/4',name:'Mazurka',from:'Poland',parts:[
 {n:'Low drum',g:0,p:0,l:{frameLow:'o...........',frameMute:'....x...o...'}},
 {n:'Tambourine',g:-11,p:.35,l:{tamb:'o..-x...o...'}},
 {n:'Wood',g:-14,p:-.3,l:{wood:'x..xo...o...'}}]},
{id:'landler',trim:3.5,m:'3/4',name:'Ländler',from:'Alps',parts:[
 {n:'Stomp',g:0,p:0,l:{cajonLow:'x...........'}},
 {n:'Hand claps',g:-9,p:.3,l:{clap:'....o...o...'}},
 {n:'Cowbell',g:-20,p:-.35,l:{bell:'o.....-.....'}}]},
{id:'valscriollo',m:'3/4',trim:2.5,name:'Vals criollo',from:'Peru',parts:[
 {n:'Cajon',g:-1,p:0,l:{cajonLow:'x.....-.....',cajonSlap:'....x.-.x.-.'}},
 {n:'Hand claps',g:-12,p:.35,l:{clap:'....o...o.o.'}},
 {n:'Spoons',g:-14,p:-.35,l:{wood:'o.-.o.-.o.-.'}}]},
{id:'joropo',m:'3/4',trim:1,name:'Joropo',from:'Venezuela',parts:[
 {n:'Maracas',g:-8,p:.35,l:{shakeDown:'x.o.o.x.o.o.',shakeUp:'.-.-.-.-.-.-'}},
 {n:'Drum',g:-1,p:0,l:{frameLow:'....x...x...',frameMute:'o...........'}},
 {n:'Wood',g:-13,p:-.3,l:{wood:'x..o..x..o..'}}]},
{id:'jazzwaltz',trim:2,m:'3/4',name:'Jazz waltz',from:'United States',parts:[
 {n:'Bell',g:-18,p:.35,l:{triMute:'x...o..-o...'}},
 {n:'Shaker',g:-11,p:-.3,l:{shakeDown:'....x.......',shakeUp:'...-...-...-'}},
 {n:'Low drum',g:-1,p:0,l:{frameLow:'x......-....',frameMute:'....-...-...'}}]},
/* 6/8: one bar is 12 steps, two beats of six */
{id:'jig',m:'6/8',name:'Jig',from:'Ireland',parts:[
 {n:'Bodhrán',g:0,p:0,l:{frameLow:'x.....x.....',frameMute:'..-.o...-.o.'}},
 {n:'Bones',g:-14,p:.35,l:{wood:'x.-.o.x.-.o.'}},
 {n:'Tambourine',g:-14,p:-.3,l:{tamb:'......x.....'}}]},
{id:'tarantella',m:'6/8',name:'Tarantella',from:'Italy',parts:[
 {n:'Tambourine',g:-7,p:.25,l:{tamb:'x.o.o.x.o.o.'}},
 {n:'Frame drum',g:0,p:0,l:{frameLow:'x.....o.....',frameHi:'....-.....-.'}},
 {n:'Hand claps',g:-13,p:-.35,l:{clap:'......x.....'}}]},
{id:'siciliana',trim:2,m:'6/8',name:'Siciliana',from:'Sicily',parts:[
 {n:'Low drum',g:0,p:0,l:{frameLow:'x...........',frameMute:'......o.....'}},
 {n:'Shaker',g:-11,p:.3,l:{shakeDown:'x..-o.x..-o.'}},
 {n:'Triangle',g:-20,p:-.35,l:{triOpen:'x...........',triMute:'......-.....'}}]},
{id:'bembe',m:'6/8',trim:1,name:'Bembé',from:'Cuba and West Africa',parts:[
 {n:'Bell',g:-13,p:.35,l:{bellMute:'x.o.oo.o.o.o'}},
 {n:'Congas',g:-3,p:0,l:{conga:'....x.....xo',congaMute:'-.-...-.-...',tumba:'......x.....'}},
 {n:'Shekere',g:-12,p:-.35,l:{cabasa:'x..o..x..o..'}}]},
{id:'huapango',m:'6/8',trim:1,name:'Huapango',from:'Mexico',parts:[
 {n:'Cajon',g:-1,p:0,l:{cajonLow:'x.....x.....',cajonSlap:'....x...-.x.'}},
 {n:'Guitar strum',g:-10,p:.3,l:{guiroShort:'x.-.o.x.o.o.'}},
 {n:'Stomp',g:-8,p:-.3,l:{frameMute:'x..o..x.x.x.'}}]},
{id:'lullaby',trim:4,m:'6/8',name:'Rocking lullaby',from:'soft and slow',parts:[
 {n:'Soft drum',g:-3,p:0,l:{frameLow:'o...........',frameMute:'......-.....'}},
 {n:'Shaker',g:-14,p:.3,l:{shakeDown:'o...-.o...-.'}},
 {n:'Triangle',g:-23,p:-.3,l:{triOpen:'-...........'}}]},
];
RHYTHMS.forEach(r=>{r.m??='4/4';r.ev=[];r.parts.forEach((p,pi)=>{for(const s in p.l)[...p.l[s]].forEach((c,i)=>{if(c!='.')r.ev.push({t:i/4,s,v:{x:1,o:.7,'-':.42}[c],pi,g:p.g+(r.trim||0),p:p.p})})});r.ev.sort((a,b)=>a.t-b.t)});
