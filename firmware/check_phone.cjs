const vm=require('node:vm'),fs=require('node:fs'),assert=require('node:assert/strict');
const requests=[],nodes={},tracks=[];
function $(id){return nodes[id]??={addEventListener(k,f){this[k]=f},blur(){},setAttribute(){}}}
const ctx=vm.createContext({$,sceneLast:-1000,sceneSource:"test",lens:0,sceneStream:null,
 document:{addEventListener(){}},running:false,vpc:null,sceneVideo:{async play(){}},
 navigator:{language:'en',mediaDevices:{async getUserMedia({video,audio}){
 assert.equal(audio,false);assert(tracks.every(t=>t.stopped));requests.push(video.facingMode.exact);
 const tr={getSettings:()=>({facingMode:video.facingMode.exact}),stop(){this.stopped=true}};
 tracks.push(tr);return {getVideoTracks:()=>[tr],getTracks:()=>[tr]}
 }}}
});
vm.runInContext('function selectLens(n){lens=n}\n'+fs.readFileSync(__dirname+'/phone.js','utf8'),ctx);
const tick=()=>new Promise(r=>setImmediate(r));
(async()=>{
 $('scenecam').click();await tick();ctx.sceneEvent('S0: start');ctx.sceneEvent('S1: start');await tick();
 assert.deepEqual(requests,['environment','user']);assert(!tracks[1].stopped);
 ctx.sceneEvent('EXQUIS review');assert(tracks[1].stopped);
 ctx.sceneEvent('S0: start');await tick();assert.equal(requests.length,2);
 $('scenecam').click();ctx.pauseCamera();await tick();assert(tracks.every(t=>t.stopped));
 console.log('Mock rear/selfie handoff, review, timeout and cancelled access passed');
})()
