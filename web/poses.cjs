// Exercise the shipped WebAssembly engine against transformed sample faces.
const fs=require('node:fs'),assert=require('node:assert/strict');
const load=name=>fs.readFileSync(__dirname+'/'+name);
const api=new WebAssembly.Instance(new WebAssembly.Module(load('exquis.wasm'))).exports;
const frames=load('pair.bin'),out=new Uint8Array(api.memory.buffer,api.frame(0),76800);
function transform(i,scale,degrees,dx,dy){
 const c=Math.cos(degrees*Math.PI/180),s=Math.sin(degrees*Math.PI/180);
 const src=frames.subarray(76800*i);
 for(let y=0;y<240;y++)for(let x=0;x<320;x++){
  const u=x-160-dx,v=y-110-dy;
  const a=Math.max(0,Math.min(318.999,160+(c*u+s*v)/scale));
  const b=Math.max(0,Math.min(238.999,110+(-s*u+c*v)/scale));
  const p=Math.floor(a)+320*Math.floor(b),f=a%1,g=b%1;
  out[x+y*320]=Math.round((1-g)*((1-f)*src[p]+f*src[p+1])+g*((1-f)*src[p+320]+f*src[p+321]));
 }
 return (i?[[112,98],[199,101]]:[[125,96],[201,94]]).flatMap(([x,y])=>[
  160+dx+scale*(c*(x-160)-s*(y-110)),110+dy+scale*(s*(x-160)+c*(y-110))]);
}
const error=(ptr,ref)=>Math.max(...new Int32Array(api.memory.buffer,ptr,4).map((v,i)=>Math.ceil(Math.abs(v-ref[i]))));
let aligned=0,miss=0,wrong=0;
for(const i of [0,1])for(const scale of [.52,.68,.85,1,1.12])for(const a of [0,-9,9])
 for(const [x,y] of [[0,0],[-32,-12],[30,14]]){
  const ref=transform(i,scale,a,x,y),p=api.locate(0);
  if(!new Int32Array(api.memory.buffer,p,5)[4])miss++;
  else if(error(p,ref)<=8)aligned++;
  else wrong++;
 }
console.log({aligned,miss,wrong});
assert(aligned>=87&&wrong<=1);
for(const i of [0,1]){
 api.reset_track();
 let tracked=0;
 for(let j=0;j<=24;j++){
  const ref=transform(i,.74+j*.01,-3+.25*j,2*j-24,j/2-6),p=api.follow(0);
  if(p&&error(p,ref)<=8)tracked++;
 }
 console.log('Pan and zoom',i,tracked,'/ 24 after first frame');
 assert(tracked>=20);
}
