'use strict';
const $=id=>document.getElementById(id),t=(fr,en)=>french?fr:en;
const modes=['slices','tiles','half'],faces=[$('a'),$('b')],video=$('video');
const backing=document.createElement('canvas');backing.width=320;backing.height=240;
const back=backing.getContext('2d',{willReadFrequently:true});
let api,fixtures,stream,mode=0,side=0,french=navigator.language.startsWith('fr'),demo=true,live=false,epoch=0;
const raw=i=>new Uint8Array(api.memory.buffer,api.frame(i),76800);
function labels(){
 document.documentElement.lang=french?'fr':'en';
 const names={lang:t('EN','FR'),start:t('Photographier à deux','Take two photos'),save:t('Enregistrer','Save strip'),cancel:t('Annuler','Cancel'),
  slices:t('Bandes','Slices'),tiles:t('Mosaïque','Mosaic'),half:'50 / 50',clear:t('Effacer les deux','Clear both'),
  retake:t('Refaire B','Retake B'),nameA:t('A · Partenaire','A · Partner'),nameB:t('B · Autoportrait','B · Selfie'),
  privacy:t('Les deux photos restent sur cet appareil.','Both photos stay on this device.'),
  proof:t('Les 3 tirages','All 3 prints'),
  same:t('Utiliser la caméra disponible','Use available camera'),
  lead:live?(side?t('B · À vous. Attendez l’ovale vert.','B · Your turn. Wait for the green oval.'):t('A · Visez votre partenaire. Attendez l’ovale vert.','A · Aim at your partner. Wait for the green oval.')):t('Deux regards, trois portraits. Photographiez votre partenaire, puis prenez un selfie.','Two people, three portraits. Photograph your partner, then take a selfie.'),
  shutter:side?t('Capturer B','Capture B'):t('Capturer A','Capture A')};
 for(const [id,value] of Object.entries(names))$(id).textContent=value;
 $('capture').hidden=!live;$('preview').hidden=live||!api;$('retry').hidden=demo;$('source').hidden=!demo||live;
 $('help').textContent=(demo?t('Exemple. ','Example. '):'')+t('Cadrage et alignement automatiques.','Automatically framed and aligned.');
}
function paint(canvas,values,thermal=false){
 const c=canvas.getContext('2d'),im=c.createImageData(canvas.width,canvas.height);
 for(let i=0;i<values.length;i++){
  const n=thermal?32-Math.ceil(values[i]/8):0;
  const v=thermal?249-Math.round(227*Math.min(1,n/30)):values[i],k=i*4;
  im.data[k]=im.data[k+1]=im.data[k+2]=v;im.data[k+3]=255;
 }
 c.putImageData(im,0,0);
}
function compose(){
 modes.forEach((key,i)=>$(key).setAttribute('aria-pressed',mode===i));
 const p=api.compose(mode);
 if(!p)return false;
 faces.forEach((canvas,i)=>paint(canvas,new Uint8Array(api.memory.buffer,api.portrait(i),224*224)));
 paint($('print'),new Uint8Array(api.memory.buffer,p,1168*384),true);
 return true;
}
function locate(i){return new Int32Array(api.memory.buffer,api.locate(i),5)[4]>0}
function guide(eye){
 const d=eye?eye[2]-eye[0]:66;
 const x=eye?(eye[0]+eye[2])/2:160,y=eye?(eye[1]+eye[3])/2+d/3:120;
 const oval=$('oval');
 for(const [k,v] of Object.entries({cx:x,cy:y,rx:d*1.1,ry:d*1.4,stroke:eye?'#cbff67':'white'}))oval.setAttribute(k,v);
 $('shutter').disabled=!eye;
}
function stop(){
 epoch++;if(stream)stream.getTracks().forEach(tr=>tr.stop());
 stream=null;video.srcObject=null;$('shutter').disabled=true;
}
function reset(){
 stop();api.clear_frames();back.clearRect(0,0,320,240);
 for(let i=0;i<2;i++){raw(i).set(fixtures.subarray(i*76800,(i+1)*76800));locate(i)}
 live=false;demo=true;labels();compose();$('status').textContent='';
}
async function openLens(i,any=false){
 stop();api.reset_track();guide(null);side=i;live=true;labels();$('same').hidden=true;$('status').textContent='';
 const stamp=epoch;
 try{
  const req={width:{ideal:1280},height:{ideal:960}};
  if(!any)req.facingMode={exact:i?'user':'environment'};
  const s=await navigator.mediaDevices.getUserMedia({video:req,audio:false});
  if(epoch!==stamp){s.getTracks().forEach(tr=>tr.stop());return}
  stream=s;video.srcObject=s;
  video.style.transform=i?'scaleX(-1)':'';
  await video.play();
  let last=-Infinity,previous=-1;
  function tick(now){
   if(epoch!==stamp||!stream)return;
   if(now-last>65 && video.currentTime!==previous && sample()){
    previous=video.currentTime;last=now;
    const ptr=api.follow(side);
    guide(ptr?new Int32Array(api.memory.buffer,ptr,5):null);
    if(ptr)$('status').textContent='';
   }else if(now-last>400){guide(null);api.reset_track()}
   requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
 }catch(err){
  if(epoch!==stamp)return;
  stop();$('same').hidden=err.name==='NotAllowedError'||any;
  $('status').textContent=err.name==='NotAllowedError'?t('Autorisez la caméra puis réessayez.','Allow camera access, then try again.'):t('Objectif indisponible sur cet appareil.','Requested lens unavailable on this device.');
 }
}
function sample(){
 const w=video.videoWidth,h=video.videoHeight;
 if(!w||!h||video.readyState<2||!stream)return;
 const scale=Math.max(320/w,240/h);
 back.save();if(side){back.translate(320,0);back.scale(-1,1)}
 back.drawImage(video,(320-w*scale)/2,(240-h*scale)/2,w*scale,h*scale);back.restore();
 const r=back.getImageData(0,0,320,240).data,g=raw(side);
 for(let j=0;j<g.length;j++){const k=j*4;g[j]=(77*r[k]+150*r[k+1]+29*r[k+2])>>8}
 return true;
}
$('shutter').onclick=()=>{
 if($('shutter').disabled||!sample())return;
 if(!locate(side)){
  guide(null);api.reset_track();$('status').textContent=t('Visage perdu. Regardez la caméra.','Face lost. Look at the camera.');return
 }
 stop();back.clearRect(0,0,320,240);
 if(!side){openLens(1);return}
 live=false;demo=false;labels();compose();
};
$('save').onclick=()=>{
 const a=document.createElement('a');a.href=$('print').toDataURL();a.download='Cadavre-exquis-'+modes[mode]+'.png';a.click();
};
$('lang').onclick=()=>{french=!french;labels()};
$('start').onclick=()=>openLens(0);$('same').onclick=()=>openLens(side,true);
$('clear').onclick=$('cancel').onclick=reset;$('retake').onclick=()=>openLens(1);
modes.forEach((key,i)=>$(key).onclick=()=>{mode=i;if(api)compose()});
document.addEventListener('visibilitychange',()=>{if(document.hidden&&live)reset()});
window.addEventListener('pagehide',()=>{if(api)reset()});
labels();
Promise.all(['exquis.wasm','pair.bin'].map(url=>fetch(url).then(r=>r.arrayBuffer()))).then(([wasm,data])=>{
 if(data.byteLength!==153600)throw Error();
 fixtures=new Uint8Array(data);
 api=new WebAssembly.Instance(new WebAssembly.Module(wasm)).exports;
 reset();$('save').disabled=$('start').disabled=false;
}).catch(()=>{$('status').textContent=t('Impossible de charger le moteur. Actualisez la page.','Could not load the mixer. Reload this page.')});
