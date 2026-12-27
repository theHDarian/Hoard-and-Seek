"use strict";
const $=id=>document.getElementById(id);
const show=(id,on)=>$(id).hidden=!on;
const text=(id,s)=>$(id).textContent=s;
const names=["Ember","Juniper"];
const gems=["Ruby apple","Sapphire mug","Jade book","Golden crown"];
const shapes=["Quill","Bangle","Mirror","Button"];
const colours={red:"#ef554e",blue:"#499cff",green:"#64c87d",yellow:"#ffca54",teal:"#48bcb6",white:"#fff8e7",black:"#384454",orange:"#ff9451",purple:"#b994fc",pink:"#ffa0bc",brown:"#ab7558"};
function icon(label,tone){
 const fill=colours[tone]||"#abc4c8";
 let shape='<path d="M7 30L21 12H59L73 30L40 70Z"/><path d="M7 30H73M21 12L40 70L59 12" stroke="#fff8" fill="none"/>';
 if(/apple|ball/.test(label))shape='<path d="M39 24Q24 12 13 27T20 62Q27 72 40 66Q55 73 63 58T65 25Q56 14 39 24"/><path fill="#93d47c" d="M39 22Q38 4 60 6Q58 20 39 22"/><ellipse fill="#fff8" cx="24" cy="32" rx="5" ry="7"/>';
 if(/mug|cup/.test(label))shape='<path d="M53 24Q82 17 70 44Q67 51 53 51" fill="none" stroke="'+fill+'" stroke-width="8"/><rect x="10" y="13" width="46" height="54" rx="9"/><ellipse cx="33" cy="16" rx="22" ry="6" fill="#243b4a" stroke="#faf4de" stroke-width="3"/><path d="M10 32H56V48H10Z" fill="'+(label===gems[1]?colours.red:"#ffe8ad")+'"/>';
 if(/book/.test(label))shape='<rect x="13" y="12" width="53" height="60" rx="7"/><rect x="16" y="55" width="48" height="13" rx="4" fill="#ffe7bd"/><path d="M16 13H29V55H16Z" fill="'+(label===gems[2]?colours.blue:"#ffde9b")+'"/><path d="M46 22L55 32L46 42L37 32Z" fill="#ffdb85"/>';
 if(/crown/.test(label))shape='<path d="M7 20L26 37L40 10L55 37L73 20L65 65H15Z"/><rect x="13" y="51" width="54" height="13" rx="4" fill="#69d389"/><path d="M40 28L47 38L40 48L33 38Z" fill="#5fb56b"/>';
 if(label==="Quill")shape='<path d="M16 68Q42 5 73 8Q70 42 37 49L40 39L28 50Z" fill="#6ee5c2"/><path d="M11 72 61 19" stroke="#ffde8f" stroke-width="5"/>';
 if(label==="Bangle")shape='<ellipse cx="40" cy="40" rx="27" ry="29" fill="none" stroke="#ffbe4b" stroke-width="12"/><path fill="none" stroke="#ffefaf" stroke-width="3" d="M15 44Q12 14 40 12"/>';
 if(label==="Mirror")shape='<g transform="rotate(24 40 40)"><rect x="35" y="40" width="10" height="36" rx="5" fill="#fcac40"/><circle cx="40" cy="29" r="23" stroke="#ffd877" stroke-width="7" fill="#69dbc9"/><path stroke="#fff9ed" stroke-width="5" d="M26 33 40 17M34 39 47 23"/></g>';
 if(label==="Button")shape='<circle cx="40" cy="40" r="30" stroke="#ffd899" stroke-width="5" fill="#57d7c1"/><circle fill="none" cx="40" cy="40" r="22" stroke="#2d8874" stroke-width="3"/><path fill="none" stroke="#276368" stroke-linecap="round" stroke-width="5" d="m33 33 14 14m0-14L33 47"/>';
 if(!label)shape='<rect x="10" y="27" width="60" height="42" rx="6" fill="#ae6940"/><path d="M10 40V30Q10 13 27 13H53Q70 13 70 30V40Z" fill="#e0904f"/><path d="M11 39H69M22 16V68M58 16V68" stroke="#ffda80" stroke-width="5"/><rect x="33" y="33" width="14" height="17" rx="3" fill="#ffda80"/>';
 return '<svg viewBox="0 0 80 80" aria-hidden="true" fill="'+fill+'">'+shape+'</svg>';
}
function choices(interpret){
 const row=$("samples"),tag=interpret?"shape":"colour";
 if(row.dataset.type===tag)return;
 row.dataset.type=tag;
 row.replaceChildren();
 (interpret?shapes:gems).forEach((name,i)=>{
   const b=document.createElement("button");
   b.innerHTML=icon(name,["red","blue","green","yellow"][i])+"<span>"+name+"</span>";
   b.onclick=()=>send("sample",{item:i});
   row.append(b);
 });
}
let cameraTimeout,reviewUntil=0,warning='',practice=true,guest=false;
let auth=JSON.parse(sessionStorage.getItem("seat")||"null"),state,busy=false,inflight=false,media=null,epoch=0;
const video=$("video"),canvas=$("still"),ctx=canvas.getContext("2d",{willReadFrequently:true});
function stop(){media?.getTracks().forEach(t=>t.stop());media=null;video.srcObject=null;}
function discard(){
 clearTimeout(cameraTimeout);epoch++;stop();document.body.classList.remove("framing");ctx.clearRect(0,0,384,384);
 reviewUntil=0;show("expiry",false);
 show("capture",false);show("samples",true);show("video",true);
 show("still",false);show("freeze",true);show("offer",false);show("camera",!practice);
}
function seat(p,i){
 const o=p.offering,me=i===state.seat;
 const d=document.createElement("div");
 d.className="player"+(me?" me":"");
 // All art markup is constant. Model output and status strings use textContent.
 const token=o?.icon?.startsWith("seal")?"Charm":state.interpret?
  ({ring:"Bangle",paddle:"Mirror",disc:"Button",rod:"Quill"})[o?.icon]:o?.label;
 d.innerHTML=icon(token,o?.colour)+'<div><b></b><span></span><span></span></div><strong></strong>';
 d.querySelector("b").textContent=names[i]+(me?" · You":"");
 const [line,sub]=d.querySelectorAll("span");
 const hue=!state.interpret&&o?.status==="Partial"?o.colour+" + "+state.prompt.toLowerCase():o?.colour;
 line.textContent=o?[o.label,hue,o.status].filter(Boolean).join(" · "):
  !p.joined?"Open seat":state.phase==="lobby"?p.ready?"Ready":"Settling in":
  p.pending?"Examining…":p.locked?"Sealed":"Searching";
 sub.textContent=o?.label?"Match "+o.match+" + speed "+o.speed+" = "+o.gold:"";
 if(state.phase==="award"&&p.ready)sub.textContent=state.final?"Rematch ready":"Ready for next round";
 d.querySelector("strong").innerHTML=p.bank+"<span>GOLD</span>";
 return d;
}
function draw(s,vision){
 if(state?.round!==s.round){
   warning="";
   if(!$("capture").hidden)discard();
 }
 state=s;gala(s);effects(s);
 const me=s.players[s.seat],other=s.players[1-s.seat],phase=s.phase;
 const hunting=phase==="hunt"&&!me.locked;
 const timed=phase==="brief"||phase==="hunt";
 const award=phase==="award",lobby=phase==="lobby";
 if(!hunting&&!$("capture").hidden)discard();
 if(reviewUntil)updateExpiry();
 document.body.classList.add("in-room");
 document.body.dataset.phase=phase;
 show("entry",false);show("match",true);show("leave",true);show("seats",true);
 show("lobby",lobby||award);show("hunt",hunting);
 show("friend",!guest&&!other.joined);
 $("friend").href="/#"+s.code;
 $("ready").disabled=me.ready;
 text("ready",me.ready?"Waiting for friend…":award?s.final?"Rematch":"Next round":"Ready up");
 show("camera",!practice&&$("capture").hidden);
 $("camera").disabled=practice||vision!=="ready";
 text("camera",vision==="ready"?"Use camera":vision==="loading"?"Judge loading…":"Samples only");
 document.title=names[s.seat]+" · Hoard & Seek";
 text("room","Room  "+s.code);
 text("mode",practice?"Sample treasures only · Cameras off":"Private room · "+(vision==="ready"?"Local Qwen ready":vision==="loading"?"Local Qwen warming up":"Camera judge off"));
 const elder=s.interpret?"The Collector":"The Treasure Hunter";
 const style=s.interpret?"Interpretation":"Appraisal";
 const series=s.length?"Round "+s.turn+" of "+s.length:"Round "+s.turn;
 text("ribbon",lobby?s.length?"The Hoard Festival":"Colour duel":award&&s.final?"Final standings":series+"   ·   "+style);
 text("kicker",elder);
 $("cast").setAttribute("aria-label","Ember and Juniper at the table of "+elder);
 const seats=$("seats");
 const display=JSON.stringify([s.round,s.seat,phase,s.players]);
 if(seats.dataset.display!==display){
   seats.dataset.display=display;
   seats.replaceChildren(...s.players.map(seat));
   if(phase==="reveal")seats.children[s.players[1].offering?1:0].classList.add("unwrapped");
   if(award&&s.final)s.players.forEach((p,i)=>{
     if(p.bank>=s.players[1-i].bank)seats.children[i].classList.add("winner");
   });
 }
 choices(s.interpret);
 show("timer",timed);
 const sec=Math.ceil(s.left/1000);
 text("seconds",sec);
 $("timer").classList.toggle("urgent",phase==="hunt"&&sec<=5);
 let title="Welcome, "+names[s.seat],line=other.joined?"Both dragons are here. Ready up to start.":"Share the room code or open the second seat in a new tab.";
 if(phase==="brief"||hunting){
   title=s.title;
   line=warning||s.notice||s.criteria;
   if(phase==="brief")line+=" Stay within easy reach.";
   if(hunting&&!$("capture").hidden)line=s.criteria;
 }
 if((phase==="hunt"&&me.locked)||phase==="judging"){
   title=me.pending?"A closer look…":"Treasure sealed";
   line=phase==="judging"?"Time’s up. Finishing the verdicts.":me.pending?
      "Checking your offering privately. Stay for a possible retry.":
      "The Elder will unwrap both treasures when everyone is ready.";
 }
 if(phase==="reveal"){
   const n=s.players[1].offering?1:0;
   const o=s.players[n].offering;
   if(o.icon?.startsWith("seal"))text("kicker",elder+(s.interpret?" · Shape charm":" · Colour charm"));
   title=names[n]+"’s offering   ·   +"+o.gold+" gold";
   line=o.line||o.status;
 }
 if(award){
   const diff=me.bank-other.bank;
   title=diff===0?"A tie!":names[diff>0?s.seat:1-s.seat]+(s.final?" wins the festival!":" leads!");
   line=s.final?"Ready for a fresh hoard? Both players must agree to a rematch.":"Next hunt · "+s.next;
 }
 text("title",title);text("line",line);
}

async function send(action,extra={},pixels=null){
 if(busy)return;
 if(action==="view"&&inflight)return;
 // Invalidate any outstanding read when clicking so a delayed poll cannot roll back a reveal.
 if(action!=="view")busy=true;
 else inflight=true;
 const move={action,...auth,round:state?.round||0,id:crypto.randomUUID(),...extra};
 const headers={"X-Council":"1","Content-Type":pixels?"application/octet-stream":"application/json"};
 if(pixels)headers["X-Move"]=JSON.stringify(move);
 const version=revision;
 if(action!=="view")revision++;
 try{
  const res=await fetch("/room",{method:"POST",headers,body:pixels||JSON.stringify(move),signal:AbortSignal.timeout(5000)});
  if(action==="view"&&version!==revision)return;
  if(!res.ok){
   if(auth&&[401,404].includes(res.status)){sessionStorage.removeItem("seat");location.replace("/");return;}
   throw Error(res.status===409?"Both seats are taken.":res.status===404?"Room not found.":"Could not complete request. Check the room and try again.");
  }
  const data=await res.json();
  if(action==="view"&&version!==revision)return;
  if(data.key){auth={code:data.state.code,token:data.key};sessionStorage.setItem("seat",JSON.stringify(auth));}
  text("error","");draw(data.state,data.vision);
 }catch(e){text("error",e.message+(auth?" Reconnecting…":""));}
 finally{if(action==="view")inflight=false;else busy=false;}
}
let revision=0;
$("create").onclick=()=>send("create",{format:"festival"});
$("classic").onclick=()=>send("create",{format:"classic"});
$("join").onsubmit=e=>{e.preventDefault();send("join",{code:$("code").value.trim().toUpperCase()});};
$("ready").onclick=()=>send("ready");
$("pass").onclick=()=>{discard();send("pass");};
$("leave").onclick=()=>{discard();sessionStorage.removeItem("seat");location.replace("/");};
$("camera").onclick=async()=>{
 if(practice||state?.phase!=="hunt"||busy)return;
 document.body.classList.add("framing");
 const id=++epoch;
 warning='';cameraTimeout=setTimeout(discard,30000);
 show("camera",false);show("samples",false);show("capture",true);
 try{
  const stream=await navigator.mediaDevices.getUserMedia({video:true,audio:false});
  if(id!==epoch){stream.getTracks().forEach(t=>t.stop());return;}
  media=stream;video.srcObject=stream;await video.play();
 }catch{if(id===epoch){discard();warning="Camera unavailable. Use a sample or pass.";text("line",warning);}}
};
function updateExpiry(){
 const left=Math.ceil(Math.min(state.left,reviewUntil-performance.now())/1000);
 text("expiry","Review ends in "+Math.max(0,left)+"s");
}
$("freeze").onclick=()=>{
 if(!media||video.readyState<2)return;
 const w=video.videoWidth,h=video.videoHeight,n=Math.min(w,h);
 ctx.drawImage(video,(w-n)/2,(h-n)/2,n,n,0,0,384,384);stop();
 reviewUntil=performance.now()+15000;
 updateExpiry();show("expiry",true);
 clearTimeout(cameraTimeout);cameraTimeout=setTimeout(discard,15000);
 show("video",false);show("still",true);show("freeze",false);show("offer",true);
};
$("offer").onclick=()=>{
 if(!reviewUntil||performance.now()>=reviewUntil){discard();return;}
 const data=ctx.getImageData(0,0,384,384).data,rgb=new Uint8Array(384*384*3);
 for(let i=0,j=0;i<data.length;i+=4){rgb[j++]=data[i];rgb[j++]=data[i+1];rgb[j++]=data[i+2];}
 discard();send("photo",{},rgb);
};
$("cancel").onclick=discard;
window.addEventListener("pagehide",discard);
if(location.hash){
 const invite=location.hash.slice(1);
 if(/^[0-9A-F]{10}$/i.test(invite)){
   $("code").value=invite;
   if(auth&&auth.code!==invite){auth=null;sessionStorage.removeItem("seat");}
   document.body.classList.add("invited");
 }
 history.replaceState(null,"","/");
}
async function start(){
 try{
  const res=await fetch("/mode",{signal:AbortSignal.timeout(5000)});
  if(!res.ok)throw Error();
  ({practice,guest}=await res.json());
  if(guest){
   show("host",false);
   text("title","Join the duel");
   text("line","Enter the code on the PICO controller. Choose a practice treasure each round.");
  }
  if(!guest&&$("code").value){
   text("title","Your seat awaits");
   text("line","Join the other dragon at the council table.");
 }
 if(practice)text("mode","Sample treasures only · Cameras off");
  show("entry",!auth);
  if(auth)send("view");
  setInterval(()=>{if(auth)send("view");},350);
 }catch{text("error","Room host unavailable. Restart the host and refresh this page.");}
}
start();
