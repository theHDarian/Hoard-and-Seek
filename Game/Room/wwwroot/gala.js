"use strict";
const gala=(()=>{
 const canvas=document.getElementById("cast");
 const still=matchMedia("(prefers-reduced-motion: reduce)");
 let room,when,theatre,previous=0;
 const clips={};
 const die=(v)=>Math.min(1,Math.max(0,v));
 const smooth=v=>die(v)*die(v)*(3-2*die(v));
 const motion=o=>({Strong:"joy",Partial:"proud",Absent:"sulk"})[o?.status]||"idle";
 const tokens=new Set(["apple","mug","book","crown","rod","ring","paddle","disc"]);
 function actor(name,act,t,x,y,z,size,yaw,once=false){
   const last=clips[name];
   const now=performance.now();
   if(!last||last.act!==act)clips[name]={act,from:last?now:now-250};
   const fade=still.matches?1:smooth((now-clips[name].from)/215);
   theatre.draw(name,act,still.matches?.47:t,x,y,z,size,yaw,5,0,fade,!once);
 }
 function prop(name,x,y,z,size,yaw=0,pitch=0,roll=0){
   if(size>.003)theatre.draw(name,"",0,x,y,z,size,yaw,pitch+5,roll);
 }
 function scene(time){
   const s=room;
   const now=still.matches?.52:time/1000;
   const award=s?.phase==="award";
   const focus=s?.phase==="reveal"?(s.players[1].offering?1:0):-1;
   const beat=focus<0?0:Math.max(0,(s.elapsed-focus*s.beat+time-when)/1000);
   const gift=focus<0?null:s.players[focus].offering;
   const inspect=focus>=0?beat<.75:s?.players[s.seat].pending;
   const dir=focus<0?0:focus*2-1;
   const lean=still.matches||focus<0?0:Math.sin(Math.PI*die(beat/1.45));
   theatre.clear();
   theatre.frame(0,1.975,13.25,4.99);
   prop("dais",0,.233,-.38,1.23);
   actor(s?.interpret?"collector":"hunter",inspect?"inspect":!gift?"idle":gift.gold?"approve":"puzzle",
         focus<0?now:beat,.133*dir*lean,.239,-.38+lean*.19,1.06,dir*(17+8*lean));
   for(let i=0;i<2;i++){
     const p=s?.players[i],side=i*2-1;
     const x=side*4.2;
     const win=award&&s.final&&p.bank>=s.players[1-i].bank;
     const focusHere=i===focus;
     let pose="idle",at=now+i*.83;
     if(!s)pose=i?"hope":"idle";
     else if(win)pose="joy";
     else if(award)pose=p.offering?.gold?"proud":motion(p.offering);
     else if(focusHere){
       pose=inspect?"proud":motion(gift);at=Math.max(0,beat-.75);
     }else if(p.ready||p.locked&&!p.shown)pose="hope";
     else if(p.shown)pose=motion(p.offering)==="joy"?"proud":motion(p.offering);
     prop(i?"laurel":"rose",x,0,0,1.115);
     actor(i?"juniper":"ember",pose,at,x,.01,0,.946,-side*(focusHere?11:22),focusHere&&!inspect);
     const inner=x-side*1.16;
     if(p?.locked&&!p.shown)prop("parcel",inner,.027,.87,.72,-side*19);
     const o=p?.offering;
     if(o?.label){
       const token=tokens.has(o.icon)||o.icon?.startsWith("seal")?o.icon:"glint";
       const lift=focusHere?.34+.144*Math.sin(2.4*now):0;
       prop(token,inner-(focusHere?side*.21:0),.028+lift+(token==="glint"?.4:0),focusHere?1.04:.87,
            focusHere?.968*smooth(beat*3):.679,-side*17+13*Math.sin(1.95*now));
     }
     for(let j=0;j<Math.min(5,Math.ceil((p?.bank||0)/70));j++)
       prop("hoard",x+side*1.13,.048+j*.115,.551,.799,j*61);
     if(focusHere&&gift.gold&&!inspect&&!still.matches){
       for(let j=0;j<(gift.match===80?10:5);j++){
         const t=(beat-.77-.086*j)*1.16;
         if(t<0||t>=1)continue;
         prop("coin",side*(1.62+3.46*t),.24+1.26*(1-t)+4.1*t*(1-t),1.25,.603,j*27,t*570,j*28);
       }
     }
     if(win||focusHere&&gift.gold&&!inspect){
       for(let j=0;j<8;j++){
         const a=j*2.4;
         const q=((focusHere&&!still.matches?beat:now)*.92+j*.213)%1,r=1.44+.565*q;
         prop("glint",x+Math.sin(a)*r,2+Math.cos(a)*r*.926,.17,Math.sin(q*Math.PI)*.43,0,0,now*54+15*j);
       }
     }
   }
 }
 const redraw=now=>{
   if(!document.hidden&&now-previous>=(still.matches?165:1000/45)){
     previous=now;
     const width=Math.round(Math.min(2070,canvas.clientWidth*Math.min(2,devicePixelRatio)));
     if(width>0&&canvas.width!==width){canvas.width=width;canvas.height=Math.round(width*4.99/13.25);}
     scene(now);
   }
   requestAnimationFrame(redraw);
 };
 const fallback=()=>document.body.classList.add("flat");
 canvas.addEventListener("webglcontextlost",fallback);
 fetch("/cast").then(r=>r.arrayBuffer()).then(buf=>{
   theatre=Theatre.create(canvas,buf);
   scene(performance.now());
   requestAnimationFrame(redraw);
   document.body.classList.add("painted");
 }).catch(fallback);
 return s=>{
   room=s;when=performance.now();
   document.body.classList.toggle("collector",s.interpret);
 };
})();
