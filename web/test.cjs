const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const load=name=>fs.readFileSync(__dirname+'/'+name);
const api=new WebAssembly.Instance(new WebAssembly.Module(load('exquis.wasm'))).exports;
const frame=i=>new Uint8Array(api.memory.buffer,api.frame(i),76800);
const locate=i=>new Int32Array(api.memory.buffer,api.locate(i),5);
const fixtures=load('pair.bin');
for(let i=0;i<2;i++){
 frame(i).set(fixtures.subarray(i*76800,(i+1)*76800));
 const e=locate(i),expected=i?[112,98,199,101]:[125,96,201,94];
 assert(e[4]>0);
 expected.forEach((v,k)=>assert(Math.abs(e[k]-v)<=8));
 console.log('Eye pair',i,...e);
}
for(let i=0;i<2;i++){
 api.reset_track();
 assert.equal(api.follow(i),0);
 assert(api.follow(i));
 const saved=frame(i).slice();
 frame(i).fill(0);assert.equal(api.follow(i),0);
 frame(i).set(saved);assert.equal(api.follow(i),0);assert(api.follow(i));
}
const strip=mode=>new Uint8Array(api.memory.buffer,api.compose(mode),1168*384);
const original=strip(0).slice();
for(const mode of [0,1,2]){
 const paper=strip(mode);
 for(let y=0;y<384;y++)for(const x of [384,776])assert(paper.subarray(1168*y+x,1168*y+x+8).every(v=>v===255));
}
// Pin the original aligned frames so a tighter crop cannot silently return.
const hashes=['97ff63df465ad65766c18c817405ed94c2cb1ecf9c3c44cbedf42e22d8a2eede','593182e6d94ef575519600fb87ef518765c276378e36afdcafb996740a7517fd'];
for(const i of [0,1]){
 const src=new Uint8Array(api.memory.buffer,api.portrait(i),224*224);
 assert.equal(require('node:crypto').createHash('sha256').update(src).digest('hex'),hashes[i]);
}
// Check the A and B corners on the paper, including the last row.
const mosaic=strip(1);
for(const y of [0,383])for(const x of [0,383]){
 const side=(x===383)^(y===383),src=new Uint8Array(api.memory.buffer,api.portrait(side),224*224);
 const grey=src[(y?223:0)*224+(x?223:0)];
 const l=Math.max(0,Math.min(255,Math.trunc((grey-128)*9/8)+128));
 assert.equal(mosaic[y*1168+x],10+((l*200)>>8));
}
for(const mode of [1,2])assert.notDeepEqual(strip(mode),original);
assert.deepEqual(strip(0),original);
for(let i=0;i<2;i++){
 frame(i).fill(i?200:40);
 const e=locate(i);
 assert.deepEqual([...e],[0,0,0,0,0]);assert.equal(api.compose(1),0);
 // Supply geometry solely for the solid-tone mixing test.
 e.set([118,94,202,94,100]);
}
for(const mode of [1,2]){
 const paper=strip(mode);
 for(let k=0;k<3;k++){
  const n=96>>k;let count=0;
  for(let y=0;y<384;y++)for(let x=0;x<384;x++){
   const b=mode===1?((Math.floor(x/n)+Math.floor(y/n)+k)&1):((x>=192)^(k===1));
   const ink=paper[y*1168+392*k+x];
   assert.equal(ink,b?173:32);count+=b;
  }
  assert.equal(count,384*192);
 }
}
locate(0).set([118,94,118,94,100]);assert.equal(api.compose(1),0);
api.clear_frames();assert(!frame(0).some(Boolean)&&!frame(1).some(Boolean));
console.log('All mosaic tiles and 192/192 splits verified');
const el={},requests=[],tracks=[],events={};
let next,time=0,blank=true;
const mock={createImageData:(w,h)=>({data:new Uint8ClampedArray(w*h*4)}),putImageData(){},
 beginPath(){},arc(){},stroke(){},save(){},restore(){},translate(){},scale(){},clearRect(){},
 drawImage(){},getImageData(){const im=this.createImageData(320,240);
 if(!blank)for(let i=0;i<76800;i++)im.data.fill(fixtures[(requests.length===2?76800:0)+i],4*i,4*i+3);
 return im}};
function node(id){
 return el[id]??={style:{},setAttribute(name,val){this[name]=val},getContext:()=>mock,
  width:id==='print'?1168:320,height:id==='print'?384:240,currentTime:0,videoWidth:640,videoHeight:480,readyState:4,async play(){}};
}
const ctx=vm.createContext({requestAnimationFrame:f=>next=f,document:{getElementById:node,createElement:node,documentElement:{},addEventListener:(k,v)=>events[k]=v},
 window:{addEventListener:(k,v)=>events[k]=v},navigator:{language:'en',mediaDevices:{async getUserMedia({video,audio}){
  assert.equal(audio,false);assert(tracks.every(t=>t.stopped));requests.push(video.facingMode.exact);
  const tr={stop(){this.stopped=true}};tracks.push(tr);return {getTracks:()=>[tr]};
 }}},fetch:async file=>({arrayBuffer:()=>load(file)})});
vm.runInContext(load('mixer.js').toString(),ctx);
const tick=()=>new Promise(resolve=>setImmediate(resolve));
(async()=>{
 await tick();assert.equal(el.start.disabled,false);
 const step=(ms=80)=>{if(ms===80)el.video.currentTime+=.08;next(time+=ms)};
 const lock=()=>{blank=false;step();assert(el.shutter.disabled);step();assert(!el.shutter.disabled);assert.equal(el.oval.stroke,'#cbff67')};
 await el.start.onclick();step();step();assert(el.shutter.disabled);
 lock();step(500);assert(el.shutter.disabled);
 lock();blank=true;step();assert(el.shutter.disabled);assert.equal(el.oval.stroke,'white');
 lock();blank=true;el.shutter.onclick();assert(el.shutter.disabled);assert.equal(requests.length,1);
 lock();el.shutter.onclick();await tick();assert(el.shutter.disabled);lock();el.shutter.onclick();
 assert.deepEqual(requests,['environment','user']);assert(tracks.every(t=>t.stopped));
 assert.equal(el.retry.hidden,false);
 for(const id of ['tiles','half','slices']){el[id].onclick();assert.equal(el[id]['aria-pressed'],true)}
 assert.equal(requests.length,2);
 el.lang.onclick();assert.equal(el.tiles.textContent,'Mosaïque');
 await el.retake.onclick();events.pagehide();assert(tracks.every(t=>t.stopped));assert(el.retry.hidden);
 console.log('Mock phone lens handoff, modes, French labels, retake and teardown passed');
})()
