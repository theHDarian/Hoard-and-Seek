"use strict";
// A browser next to a headset should not echo the same reveal unless asked.
const effects=(()=>{
  const toggle=document.getElementById("sound");
  const clips={};
  let ctx,gain,enabled=false,round=-1,last=-1,paid=false,finale=false;
  function play(key,volume,speed=1,loop=false){
    if(!ctx||!clips[key]||(!enabled&&!loop))return;
    const sample=ctx.createBufferSource(),scale=ctx.createGain();
    sample.buffer=clips[key];
    sample.playbackRate.value=speed;sample.loop=loop;
    scale.gain.value=volume;
    sample.connect(scale).connect(gain);
    sample.start();
  }
  async function start(){
    ctx=new AudioContext();
    gain=ctx.createGain();gain.connect(ctx.destination);
    await ctx.resume();
    await Promise.all(["Parcel","Treasure","Wings","Breeze"].map(async key=>{
      const r=await fetch("/effects/"+key);
      if(!r.ok)throw Error();
      clips[key]=await ctx.decodeAudioData(await r.arrayBuffer());
    }));
    play("Breeze",.18,1,true);
  }
  function volume(){
    if(gain)gain.gain.setTargetAtTime(enabled&&!document.hidden?1:0,ctx.currentTime,.02);
  }
  document.addEventListener("visibilitychange",volume);
  toggle.onclick=async()=>{
    toggle.disabled=true;
    try{
      if(!ctx)await start();
      if(ctx.state==="suspended")await ctx.resume();
      enabled=!enabled;volume();
      toggle.setAttribute("aria-pressed",String(enabled));
      toggle.textContent=enabled?"Sound on":"Sound off";
      toggle.disabled=false;
    }catch{
      enabled=false;volume();
      toggle.textContent="Sound unavailable";
    }
  };
  document.addEventListener("click",e=>{
    if(e.target.closest("button"))play("Parcel",.21,1.55);
  });
  return s=>{
    if(round!==s.round){round=s.round;last=-1;finale=false;}
    if(s.phase==="reveal"){
      const i=s.players[1].offering?1:0;
      const o=s.players[i].offering,ms=s.elapsed-i*s.beat;
      if(i!==last){
        last=i;paid=false;
        if(ms<650&&o?.label)play("Parcel",.62,i?.96:1.04);
      }
      if(!paid&&ms>=1400){
        paid=true;
        if(ms<2250&&o.gold>0)play("Treasure",o.match===80?.85:.62,i?.96:1.04);
      }
    }
    if(!finale&&s.final&&s.phase==="award"){
      finale=true;
      if(last===1)play("Wings",.67);
    }
  };
})();
