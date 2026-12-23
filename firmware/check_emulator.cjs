/* Exercise the offline HTML and the actual emu-rs WASM with a minimal DOM. */
const vm=require('node:vm'),fs=require('node:fs'),assert=require('node:assert/strict');
const html=fs.readFileSync(process.argv[2],'utf8');
const code=html.split('<script type="module">')[1].split('</script>')[0];
let frame,time=0;
const nodes={},ui={};
class Item{
 constructor(){this.classList={toggle(){},add(){}};this.style={setProperty(){}};this.dataset={}}
 addEventListener(k,f){this[k]=f}
 add(){} setAttribute(){} getContext(){return this}
 createImageData(w,h){return {data:new Uint8ClampedArray(w*h*4)}}
 putImageData(){} drawImage(){} translate(){} rotate(){}
}
function node(id){
 assert(html.includes('id="'+id+'"'),id);
 return nodes[id]??=new Item();
}
const document={documentElement:new Item(),getElementById:node,createElement:()=>new Item(),querySelectorAll:()=>[],addEventListener(){}};
const window={addEventListener(k,f){ui[k]=f}};
const env=vm.createContext({document,window,Image:Item,Option:Item,ImageData:Item,HTMLButtonElement:Item,
 performance:{now:()=>time},navigator:{language:'en'},atob,TextDecoder,TextEncoder,requestAnimationFrame:f=>frame=f});
vm.runInContext(code,env);
(async()=>{
 for(let i=0;i<100&&!frame;i++)await new Promise(r=>setTimeout(r,15));
 const v=window.vpcemu.vpc;
 assert(v, nodes.message?.textContent);
 const advance=t=>{while(v.now<t){time+=50;frame();assert.equal(v.stopReason,0)}};
 const tap=code=>{const e={code,preventDefault(){}};ui.keydown(e);ui.keyup(e)};
 advance(3);assert.match(nodes.lens.textContent,/^A/);tap('Space');
 advance(5.7);assert.match(nodes.lens.textContent,/^B/);tap('Space');
 advance(7.3);tap('Space');advance(8);tap('Space');advance(9);tap('Enter');
 advance(45);
 for(const needle of ['EXQUIS side 0 auto 1','EXQUIS side 1 auto 1','EXQUIS review','EXQUIS mode 1','EXQUIS mode 2','print done lines 384 feed 8 strobes']){
  assert(window.vpcemu.logLines.some(l=>l.includes(needle)),needle);console.log(needle);
 }
 assert.equal(window.vpcemu.logLines.filter(l=>l.includes('print done lines 384 feed 8 strobes')).length,2);
 assert(window.vpcemu.logLines.some(l=>l.includes('print done lines 384 feed 120 strobes')));
 assert.equal(v.paperRows,1288);assert.equal(v.counter(1),0n);
 assert.equal(nodes.proof.width,1288);
 if(process.argv[3])fs.writeFileSync(process.argv[3],v.paperRgba(0,v.paperRows));
 console.log('Offline emulator passed');
})()
