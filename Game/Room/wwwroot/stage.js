"use strict";
// The browser seat reads the same compact, rigidly skinned models and
// authored performances as Unity. All geometry is local to the room host.
const Theatre = (() => {
 const vertex=`#version 300 es
 layout(location=0) in vec3 coord;
 layout(location=1) in vec3 normal;
 layout(location=2) in vec4 pigment;
 layout(location=3) in float bone;
 uniform mat4 poses[48];
 uniform vec4 framing;
 out vec3 N;
 out vec4 dye;
 void main(){
   mat4 local=poses[int(bone)];
   vec3 p=(local*vec4(coord/4096.,1.)).xyz;
   gl_Position=vec4((p.xy-framing.xy)*framing.zw,-.102*p.z,1.-.032*p.z);
   N=normalize(mat3(local)*normal);
   dye=pigment;
 }`;
 const fragment=`#version 300 es
 precision highp float;
 in vec3 N;
 in vec4 dye;
 out vec4 pixel;
 void main(){
   vec3 n=normalize(N);
   vec3 sun=normalize(vec3(-.55,.77,.64));
   float d=clamp(dot(n,sun)*.56+.5,0.,1.);
   float b=pow(1.-abs(n.z),3.);
   vec3 glow=mix(vec3(.53,.46,.59),vec3(1.13,1.08,1.02),smoothstep(.02,1.,d));
   glow+=vec3(.06,.092,.125)*max(0.,n.x-.3*n.y);
   vec3 colour=dye.rgb*glow+vec3(.28,.22,.14)*b*max(0.,n.y+.3);
   float spec=pow(max(0.,dot(n,normalize(sun+vec3(0.,0.,1.)))),34.);
   colour+=spec*mix(.042,.55,dye.a);
   pixel=vec4(mix(colour,dye.rgb,.64*step(.94,dye.a)),1.);
 }`;

 // Column-major affine matrices. Pivots in the file are in bind space.
 function identity(){const a=new Float32Array(16);a[0]=a[5]=a[10]=a[15]=1;return a;}
 function product(a,b,m){
   for(let i=0;i<16;i+=4){
     const x=b[i],y=b[i+1],z=b[i+2],w=b[i+3];
     for(let j=0;j<4;j++)m[i+j]=a[j]*x+a[4+j]*y+a[8+j]*z+a[12+j]*w;
   }
 }
 function matrix(m,px,py,pz,x,y,z,w,sx,sy,sz){
   const k=2/(x*x+y*y+z*z+w*w);
   m[0]=(1-k*(y*y+z*z))*sx;m[1]=k*(x*y+w*z)*sx;m[2]=k*(x*z-w*y)*sx;
   m[4]=k*(x*y-w*z)*sy;m[5]=(1-k*(x*x+z*z))*sy;m[6]=k*(y*z+w*x)*sy;
   m[8]=k*(x*z+w*y)*sz;m[9]=k*(y*z-w*x)*sz;m[10]=(1-k*(x*x+y*y))*sz;
   m[12]=px;m[13]=py;m[14]=pz;m[15]=1;
 }
 function place(m,x,y,z,size,yaw,pitch=0,roll=0){
   const a=pitch*Math.PI/360,b=yaw*Math.PI/360,c=roll*Math.PI/360;
   const X=Math.sin(a),Y=Math.sin(b),Z=Math.sin(c),i=Math.cos(a),j=Math.cos(b),k=Math.cos(c);
   matrix(m,x,y,z,X*j*k+i*Y*Z,i*Y*k-X*j*Z,i*j*Z-X*Y*k,i*j*k+X*Y*Z,size,size,size);
 }
 const rest=[0,0,0,0,0,0,1,1,1,1];
 class Actor {
   constructor(gl,r){
     this.name=r.str();
     const n=r.u8(),nv=r.u32(),ni=r.u32(),clips=r.u8();
     this.bones=[];
     this.data=new Float32Array(n*16);
     this.rig=identity();
     this.local=identity();
     this.clips={};
     for(let i=0;i<n;i++){
       const name=r.str(),parent=r.i8(),pivot=[r.f(),r.f(),r.f()];
       const anchor=parent<0?[0,0,0]:this.bones[parent].pivot;
       this.bones.push({name,parent,pivot,offset:pivot.map((v,j)=>v-anchor[j]),world:identity(),
                        pose:this.data.subarray(i*16,i*16+16),v:new Float32Array(rest),from:new Float32Array(rest)});
     }
     this.vao=gl.createVertexArray();
     gl.bindVertexArray(this.vao);
     const buffer=(kind,bytes)=>{
       gl.bindBuffer(kind,gl.createBuffer());
       gl.bufferData(kind,r.bytes(bytes),gl.STATIC_DRAW);
     };
     buffer(gl.ARRAY_BUFFER,nv*14);
     const attr=(i,size,type,norm,start)=>{
       gl.enableVertexAttribArray(i);
       gl.vertexAttribPointer(i,size,type,norm,14,start);
     };
     attr(0,3,gl.SHORT,false,0);
     attr(1,3,gl.BYTE,true,6);
     attr(2,4,gl.UNSIGNED_BYTE,true,9);
     attr(3,1,gl.UNSIGNED_BYTE,false,13);
     buffer(gl.ELEMENT_ARRAY_BUFFER,ni*2);
     this.count=ni;
     for(let j=0;j<clips;j++){
       const name=r.str(),duration=r.f(),frames=r.u8(),count=r.u8(),tracks=[];
       for(let k=0;k<count;k++){
         const bone=r.u8(),samples=r.u8(),v=new Float32Array(samples*10);
         for(let h=0;h<v.length;h++)v[h]=r.i16()/4096;
         tracks[bone]=v;
       }
       this.clips[name]={duration,frames,tracks};
     }
   }
   play(action,time,fade,wrap){
     const clip=this.clips[action];
     const cursor=clip?(wrap?(time/clip.duration)%1:Math.min(1,time/clip.duration))*clip.frames:0;
     const frame=Math.floor(cursor),a=cursor-frame;
     if(action!==this.last){
       for(const b of this.bones)b.from.set(b.v);
       if(!this.last)fade=1;
       this.last=action;
     }
     for(let i=0;i<this.bones.length;i++){
       const b=this.bones[i],v=b.v,k=b.offset,p=b.pivot,tr=clip?.tracks[i]||rest;
       const lo=tr.length===10?0:frame*10,hi=Math.min(tr.length-10,lo+10);
       for(let j=0;j<10;j++){
         const target=tr[lo+j]+a*(tr[hi+j]-tr[lo+j]);
         v[j]=b.from[j]+(target-b.from[j])*fade;
       }
       matrix(this.local,k[0]+v[0],k[1]+v[1],k[2]+v[2],v[3],v[4],v[5],v[6],v[7],v[8],v[9]);
       product(b.parent<0?this.rig:this.bones[b.parent].world,this.local,b.world);
       const m=b.pose;
       m.set(b.world);
       for(let j=0;j<3;j++)m[12+j]-=m[j]*p[0]+m[j+4]*p[1]+m[j+8]*p[2];
     }
   }
 }
 function create(canvas,data){
   const gl=canvas.getContext("webgl2",{alpha:true,antialias:true,premultipliedAlpha:true});
   if(!gl)throw Error("No WebGL 2");
   function shader(type,code){
     const s=gl.createShader(type);
     gl.shaderSource(s,code);gl.compileShader(s);
     if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));
     return s;
   }
   const prog=gl.createProgram();
   gl.attachShader(prog,shader(gl.VERTEX_SHADER,vertex));
   gl.attachShader(prog,shader(gl.FRAGMENT_SHADER,fragment));
   gl.linkProgram(prog);
   if(!gl.getProgramParameter(prog,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(prog));
   gl.useProgram(prog);gl.enable(gl.DEPTH_TEST);
   const poses=gl.getUniformLocation(prog,"poses[0]"),framing=gl.getUniformLocation(prog,"framing");
   let k=0;
   const view=new DataView(data),reader={
     u8:()=>view.getUint8(k++),i8:()=>view.getInt8(k++),
     i16:()=>view.getInt16((k+=2)-2,true),u32:()=>view.getUint32((k+=4)-4,true),
     f:()=>view.getFloat32((k+=4)-4,true),bytes:n=>new Uint8Array(data,(k+=n)-n,n),
     str:()=>String.fromCharCode(...reader.bytes(reader.u8()))
   };
   if(String.fromCharCode(...reader.bytes(4))!=="HSD1")throw Error("Unrecognised cast");
   const cast={},count=reader.u8();
   for(let i=0;i<count;i++){
     const actor=new Actor(gl,reader);
     cast[actor.name]=actor;
   }
   if(k!==data.byteLength)throw Error("Cast length mismatch");
   return {
     clear(){
       gl.viewport(0,0,canvas.width,canvas.height);
       gl.clearColor(0,0,0,0);
       gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
     },
     frame(x,y,w,h){gl.uniform4f(framing,x,y,2/w,2/h);},
     draw(name,act,time,x,y,z,size,yaw,pitch=0,roll=0,fade=1,wrap=true){
       const model=cast[name];
       if(!model)return;
       place(model.rig,x,y,z,size,yaw,pitch,roll);
       model.play(act,Math.max(0,time),fade,wrap);
       gl.bindVertexArray(model.vao);
       gl.uniformMatrix4fv(poses,false,model.data);
       gl.drawElements(gl.TRIANGLES,model.count,gl.UNSIGNED_SHORT,0);
     }
   };
 }
 return {create};
})();
