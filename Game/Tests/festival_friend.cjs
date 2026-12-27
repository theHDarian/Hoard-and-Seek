// Edge seat for festival_device.py. The transient invitation travels over a pipe.
// Only scores go back to the parent. No profile, screen recording or camera.
const {chromium}=require("playwright-core");
const check=require("node:assert/strict");
const {createInterface}=require("node:readline");

async function run(){
 const input=createInterface({input:process.stdin});
 let browser,step="starting Edge";
 try{
   const lines=input[Symbol.asyncIterator]();
   const {port,code,practice}=JSON.parse((await lines.next()).value);
   check.ok(Number.isInteger(port)&&port>0&&port<=65535);
   check.match(code,/^[A-Z0-9]+$/);
   browser=await chromium.launch({channel:"msedge",headless:true,args:["--no-first-run","--disable-sync"]});
   const p=await browser.newPage({viewport:{width:1280,height:800}});
   let failures=0;
   p.on("pageerror",()=>failures++);
   p.on("response",r=>{if(!r.ok())failures++;});
   p.setDefaultTimeout(40000);
   const banks=async()=> (await p.locator("#seats strong").allTextContents()).map(t=>{
     check.match(t,/^\d+GOLD$/);
     return parseInt(t,10);
   });
   step="joining";
   await p.goto("http://127.0.0.1:"+port+"/#"+code);
   await p.click("#joinButton");
   await p.waitForSelector("body[data-phase=lobby] #ready");
   const scores=[];
   let prior=[0,0];
   for(const [turn,label,choice] of [[1,"Something red",1],[2,"A tiny knight's shield",1],
                                      [3,"Something blue",3],[4,"A fairy's wand",2]]){
     step="round "+turn+" hunt";
     await p.click("#ready");
     await p.waitForSelector("body[data-phase=hunt] #samples button");
     check.equal(await p.locator("#title").textContent(),label);
     check.equal(await p.locator("#camera").isVisible(),!practice);
     check.deepEqual(await banks(),prior);
     step="round "+turn+" hidden submission";
     await p.locator(".player").first().getByText("Sealed",{exact:true}).waitFor();
     check.ok(!(await p.locator("#seats").textContent()).includes("Match "));
     check.deepEqual(await banks(),prior);
     // The other client should have time to display its private judgement.
     const next=await lines.next();
     check.equal(next.value,"sealed "+turn);
     await p.locator("#samples button").nth(choice).click();
     step="round "+turn+" first reveal";
     await p.waitForSelector("body[data-phase=reveal] .player:nth-child(1).unwrapped");
     check.ok(!(await p.locator(".player").nth(1).textContent()).includes("Match "));
     check.deepEqual(await banks(),prior);
     if(turn===2)await p.reload();
     step="round "+turn+" second reveal";
     await p.waitForSelector("body[data-phase=reveal] .player:nth-child(2).unwrapped");
     check.deepEqual(await banks(),prior);
     step="round "+turn+" scores";
     await p.waitForSelector("body[data-phase=award] #ready");
     check.equal(await p.locator("#ready").textContent(),turn===4?"Rematch":"Next round");
     prior=await banks();
     scores.push(prior);
   }
   step="rematch";
   await p.click("#ready");
   await p.waitForSelector("body[data-phase=brief],body[data-phase=hunt]");
   check.equal(await p.locator("#title").textContent(),"Something green");
   check.deepEqual(await banks(),[0,0]);
   check.equal(failures,0);
   process.stdout.write(JSON.stringify(scores)+"\n");
 }catch(e){
   console.error("Browser seat failed during "+step+" ("+e.name+")");
   process.exitCode=1;
 }finally{
   if(browser)await browser.close();
   input.close();
 }
}
run();
