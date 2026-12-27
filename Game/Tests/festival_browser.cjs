// Browser-to-browser rehearsal on the production room service. No images
// from cameras. Requires Playwright Core and an installed Edge browser.
const {chromium}=require("playwright-core");
const {spawn}=require("node:child_process");
const {once}=require("node:events");
const path=require("node:path");
const fs=require("node:fs");
const check=require("node:assert/strict");
const out=path.resolve(__dirname,"../Build");
const shots=process.argv.includes("--screens");
const mobile=process.argv.includes("--mobile");
const preview=process.argv.includes("--preview");
const posters=process.argv.includes("--posters");
const flat=process.argv.includes("--flat");
const quiet=process.argv.includes("--reduced-motion");
const simulated=process.argv.includes("--simulated-camera");
fs.mkdirSync(out,{recursive:true});

// Keep the normal video/canvas/RGB transport and the actual local model.
// Only the source is replaced. The browser never requests camera access.
function labCamera(){
 let track=null;
 const stats=window.lab={opens:0,isStopped:()=>!track || track.readyState==="ended"};
 Object.defineProperty(navigator.mediaDevices,"getUserMedia",{value:async options=>{
   if(options.audio!==false||!options.video)throw Error("Unexpected media request");
   if(++stats.opens===1)throw new DOMException("Simulated denial","NotAllowedError");
   const canvas=document.createElement("canvas");
   canvas.width=640;canvas.height=480;
   const ctx=canvas.getContext("2d");
   const stream=canvas.captureStream(12);
   track=stream.getVideoTracks()[0];
   const paint=()=>{
     ctx.fillStyle="#2c46d2";ctx.fillRect(0,0,640,480);
     ctx.fillStyle="#8c8c8c";ctx.fillRect(80,0,480,480);
     ctx.fillStyle=stats.opens===2?"#1ca951":"#da232b";ctx.fillRect(160,80,320,320);
     if(track.readyState==="live")requestAnimationFrame(paint);
   };
   paint();
   return stream;
 }});
}

async function offerFixture(p,screen){
 const requests=[];
 p.on("request",r=>{
   if(r.headers()["content-type"]==="application/octet-stream")requests.push(r.postDataBuffer().length);
 });
 check.equal(await p.evaluate(()=>lab.opens),0);
 await p.click("#camera");
 await p.waitForFunction(()=>document.querySelector("#line").textContent.includes("Camera unavailable"));
 check.ok(await p.locator("#samples button").first().isVisible());
 for(let n=2;n<=3;n++){
   await p.click("#camera");
   await p.waitForFunction(()=>document.querySelector("#video").readyState>=2);
   await p.click("#freeze");
   await p.waitForSelector("#offer");
   check.ok(await p.evaluate(()=>lab.isStopped()));
   check.deepEqual(requests,[]);
   const [r,g,b,edge]=await p.evaluate(()=>{
     const ctx=document.querySelector("#still").getContext("2d");
     return [...ctx.getImageData(192,192,1,1).data.slice(0,3),ctx.getImageData(10,190,1,1).data[2]];
   });
   check.ok(n===2?g>r+75:r>g+100);
   check.ok(b<90&&edge>120&&edge<160,"Wrong crop");
   if(n===2)await p.click("#cancel");
   else{await screen("review");await p.click("#offer");}
   check.equal(await p.evaluate(()=>document.querySelector("#still").getContext("2d").getImageData(192,192,1,1).data[3]),0);
 }
 await p.waitForFunction(()=>document.querySelector("#title").textContent==="Treasure sealed");
 check.deepEqual(requests,[384*384*3]);
}

async function run(){
 const host=spawn("dotnet",["bin/Debug/net10.0/Council.dll","--test",...(simulated?["--vision"]:[])],
    {cwd:path.resolve(__dirname,"../Room"),windowsHide:true,stdio:["pipe","pipe","inherit"]});
 let browser;
 try{
   const exit=once(host,"close");
   const url=String((await Promise.race([once(host.stdout,"data"),exit]))[0]).trim();
   check.match(url,/^http:\/\/127\.0\.0\.1:\d+$/);
   browser=await chromium.launch({channel:"msedge",headless:true,args:["--no-first-run","--disable-sync"]});
   const viewport=mobile?{width:390,height:844}:{width:1366,height:768};
   const failures=[];
   const seat=async target=>{
     const p=await browser.newPage({viewport,reducedMotion:quiet?"reduce":"no-preference"});
     if(simulated)await p.addInitScript(labCamera);
     if(flat)await p.addInitScript(()=>{
        const get=HTMLCanvasElement.prototype.getContext;
        HTMLCanvasElement.prototype.getContext=function(kind,...args){
          return kind==="webgl2"?null:get.call(this,kind,...args);
        };
     });
     p.on("pageerror",e=>failures.push(e.message));
     p.on("response",r=>{if(!r.ok())failures.push("HTTP "+r.status()+" "+new URL(r.url()).pathname);});
     p.setDefaultTimeout(20000);
     await p.goto(target);
     await p.waitForSelector("#entry");
     await p.waitForSelector("body.painted,body.flat");
     await p.evaluate(()=>document.fonts.ready);
     check.ok(await p.locator(flat?"body.flat":"body.painted").count(),"Cast failed");
     return p;
   };
   const a=await seat(url);
   if(posters){
     // Render camera-free, transparent fallback artwork with our actual meshes.
     for(const who of ["hunter","collector"]){
       const data=await a.evaluate(async who=>{
         const canvas=document.createElement("canvas");
         canvas.width=1855;canvas.height=699;
         const model=Theatre.create(canvas,await (await fetch("/cast")).arrayBuffer());
         model.clear();
         model.frame(0,1.975,13.25,4.99);
         model.draw("dais","",0,0,.233,-.38,1.23,0,5);
         model.draw(who,"idle",.44,0,.239,-.38,1.06,0,5);
         for(const side of [-1,1]){
           model.draw(side===1?"laurel":"rose","",0,side*4.2,0,0,1.115,0,5);
           model.draw(side===1?"juniper":"ember",side===1?"hope":"idle",.33,side*4.2,.01,0,.946,-side*22,5);
         }
         return canvas.toDataURL("image/webp",.94);
       },who);
       check.match(data,/^data:image\/webp;base64,/);
       const target=path.resolve(__dirname,"../Room/wwwroot",who==="hunter"?"council.webp":"collector.webp");
       fs.writeFileSync(target,Buffer.from(data.split(",")[1],"base64"));
     }
     console.log("Saved both fallback portraits");return;
   }
   const screen=async(name,p=a)=>{
     if(shots)await p.screenshot({path:path.join(out,(flat?"static-":mobile?"phone-":"room-")+name+".png"),fullPage:true});
     const dims=await p.evaluate(()=>[innerWidth,document.documentElement.scrollWidth,document.body.scrollHeight]);
     check.ok(dims[1]<=dims[0]+2,"horizontal overflow in "+name);
     console.log(name,dims.join("x"));
   };
   await screen("entry");
   if(!flat){
     await a.click("#sound");
     await a.waitForSelector('#sound[aria-pressed="true"]');
     await a.click("#sound");
     check.equal(await a.locator("#sound").textContent(),"Sound off");
   }
   await a.click("#create");
   await a.waitForSelector("#friend");
   const b=await seat(await a.locator("#friend").evaluate(el=>el.href));
   await b.click("#joinButton");
   await b.waitForSelector("#ready");
   if(!flat)await b.click("#sound");
   await a.waitForFunction(()=>document.querySelector("#friend").hidden);
   if(simulated)await a.waitForFunction(()=>document.querySelector("#mode").textContent.includes("Qwen ready"),null,{timeout:300000});
   await screen("lobby");
   if(preview){check.deepEqual(failures,[]);return;}
   for(const [n,label,i,j] of [[1,"Something red",0,2],[2,"A tiny knight's shield",1,3],
                              [3,"Something blue",2,1],[4,"A fairy's wand",0,2]]){
     await a.click("#ready");await b.click("#ready");
     await Promise.all([a,b].map(p=>p.waitForSelector("body[data-phase=hunt] #samples button")));
     check.equal(await a.locator("#title").textContent(),label);
     if(n===2){
       if(flat)check.match(await a.locator("#portraits").evaluate(e=>getComputedStyle(e).backgroundImage),/collector.webp/);
       await screen("shield");
     }
     if(simulated&&n===1)await offerFixture(a,screen);
     else await a.locator("#samples button").nth(i).click();
     await a.waitForFunction(()=>document.querySelector("#title").textContent==="Treasure sealed");
     check.ok(!(await b.locator("#seats").textContent()).includes("Match "));
     if(n===2)await screen("locked");
     await b.locator("#samples button").nth(j).click();
     await a.waitForSelector("body[data-phase=reveal] .unwrapped");
     if(n===1){
       if(simulated){
         check.match(await a.locator("#kicker").textContent(),/Colour charm/);
         check.match(await a.locator(".player").first().textContent(),/Strong/);
         console.log("PASS denied camera, crop, discard and one confirmed synthetic still");
       }
       await screen("opening");
       if(!flat)check.equal(await b.locator("#sound").textContent(),"Sound on");
     }
     if(n===2){
        await a.waitForTimeout(1350);
        await screen("ruling");
        await b.reload();
     }
     await b.waitForSelector("body[data-phase=reveal] .player:nth-child(2).unwrapped");
     if(n===2){await b.waitForTimeout(1260);await screen("jump",b);}
     await Promise.all([a,b].map(p=>p.waitForSelector("body[data-phase=award] #ready")));
     const banks=async p=>p.locator("#seats strong").allTextContents();
     check.deepEqual(await banks(a),await banks(b));
     check.equal(await a.locator("#ready").textContent(),n===4?"Rematch":"Next round");
     console.log(label,await banks(a));
   }
   await screen("final");
   await a.click("#ready");await b.click("#ready");
   await a.waitForSelector("body[data-phase=brief]");
   check.equal(await a.locator("#title").textContent(),"Something green");
   check.deepEqual(await a.locator("#seats strong").allTextContents(),["0GOLD","0GOLD"]);
   check.deepEqual(failures,[]);
   console.log("PASS browser mixed match, reload and rematch");
 }finally{
   if(browser)await browser.close();
   if(host.exitCode===null)host.stdin.end("stop\n");
 }
}
run().catch(e=>{console.error(e);process.exitCode=1;});
