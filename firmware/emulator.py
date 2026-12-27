"""One-file offline edition of Jonathan Perret's emu-rs with our actual firmware."""
import base64,hashlib,html,json,re,subprocess,sys
from pathlib import Path
cam=Path(__file__).resolve().parents[1]
import build
root,wasm,out=map(Path,sys.argv[1:4])
report=sys.argv[4:]==['--report']
def upstream(file):
    return subprocess.check_output(['git','-C',root,'show',build.VPC+':emu-rs/web/'+file],text=True)
def enc(file):
    return base64.b64encode(file.read_bytes()).decode()
assert hashlib.sha256(wasm.read_bytes()).hexdigest()=='26ee2b28effd8cf4899f0fddf9dd9ae0c9de7b598ae4590b804576b76dcdea40'
folder=cam/('out/exquis-report' if report else 'out/exquis-square')/'printer5/build'
manifest=folder/'pd1000.manifest.json'
info=json.loads(manifest.read_text())
assert info['board']=='vision-211646' and info['build_id']==('cf1926eadb02c8d9' if report else '02c524523b2553e2')
files={manifest.name:enc(manifest),'vpc.wasm':enc(wasm),'pair':enc(cam/'web/pair.bin')}
for seg in info['segments']:
    f=folder/seg['file']
    assert hashlib.sha256(f.read_bytes()).hexdigest()==seg['sha256']
    files[f.name]=enc(f)
src=upstream('app.js')
src=src[src.index('const $ ='):]
def cut(a,b,value=''):
    global src
    i=src.index(a)
    src=src[:i]+value+src[src.index(b,i):]
cut('    doom:', '    pd1000:')
cut('        note: "Pocket Dimensional', '};\n// A copy', '''        note: navigator.language.startsWith("fr") ?
         "Espace pour A puis B. Attendez l’image de chaque objectif. Espace change le montage, Entrée imprime les trois photos, ↑ ↓ agrandissent, ← reprend, → change la langue." :
         "Space captures A, then B. Wait for each lens to appear. Space changes the mix, Enter prints all three photos, ↑ ↓ zoom, ← retakes, → changes language." },
''')
cut('async function fetchBytes','async function fetchAssets','async function fetchBytes(url){return binary(url.split("/").pop())}\n')
cut('// ---- reload when','// ---- program choice')
cut('// ---- sound:','// ---- buttons','const dac=null; function startAudio(){}\n')
cut('// The test scene is animated:', 'function sceneCover', '''
const pair=binary('pair');
let lens=0;
function selectLens(n){
 lens=n;
 $("lens").textContent=n?"B · Selfie":"A · Portrait";
 sceneLast=-1000;
}
function sceneTest(){
 const data=new Uint8Array(640*480);
 for(let i=0;i<data.length;i++)data[i]=pair[lens*76800+(i>>1)%320+320*Math.floor(i/1280)];
 vpc.setScene(data);
}
''')
cut('async function sceneCamera()', '// ---- the printed paper',Path(__file__).with_name('phone.js').read_text()+'\n')
src=src.replace('function log(text) {','function log(text) { sceneEvent(text);')
src=src.replace('    vpc.reset();','    reviewing=false;selectLens(0);vpc.reset();')
src=src.replace('if (!vpc || !running) return;', 'if (!vpc || !running || waiting) return;')
src=src.replace('if (stop && !stopShown) {', 'if (stop && !stopShown) {sceneStop();sceneShow();')
src=src.replace('if (vpc && files.size) start();','if (vpc && files.size){examples();start();}')
src=src.replace('fetch("vpc.wasm", { cache: "no-store" })','binary("vpc.wasm")')
src=src.replace('picture.src = "camera.png";','picture.src = document.getElementById("bodyPhoto").src;')
src=src.replace('Escape: 0, KeyP: 0, Tab: 0','Escape: 0, KeyP: 0')
src=src.replace('if (vpc) vpc.key(key, true);','''if (vpc) vpc.key(key,true);
    if(key===3 && reviewing){
        reviewing=false;
        if(sceneSource==="camera")sceneCamera(oneCamera);
    }''')
src=src.replace('held.push({ source, key });','held.push({ source, key, time: vpc?.now??0 });')
src=src.replace('    const [{ key }] = held.splice(i, 1);','''    if (vpc && !vpc.stopReason && vpc.now-held[i].time<.12){held[i].pending=true;return;}
    const [{ key }] = held.splice(i, 1);''')
src=src.replace('    sceneFeed(false);','''    for (const h of held.slice()) if (h.pending) release(h.source);
    sceneFeed(false);''')
src=src.replace('paperCanvas.toBlob(blob => {','''landscapePaper().toBlob(blob => {''')
src+='''
function landscapePaper(){
 const c=document.createElement("canvas");
 c.width=paperCanvas.height;c.height=384;
 const g=c.getContext("2d");g.translate(0,384);g.rotate(-Math.PI/2);g.drawImage(paperCanvas,0,0);
 return c;
}
window.addEventListener("pagehide",pauseCamera);
'''
src=src.replace('    $("paperbox").hidden = rows === 0;', '''    $("paperbox").hidden = rows === 0;
    $("proof").hidden=rows===0;''')
src=src.replace('    const scroller = $("paperscroll");','''    const preview=$("proof");
    preview.width=rows; preview.height=384;
    preview.getContext("2d").drawImage(landscapePaper(),0,0);
    const scroller = $("paperscroll");''')
glue=upstream('vpc.js').replace('export const ','const ').replace('export class ','class ')
code="""window.VPC_ONLY='pd1000';
document.documentElement.style.setProperty('--bodyPhoto','url('+document.getElementById('bodyPhoto').src+')');
const bundled="""+json.dumps(files)+""";
const binary=name=>Uint8Array.from(atob(bundled[name]),c=>c.charCodeAt(0));
"""+glue+'\n'+src
h=upstream('index.html').replace('Vision Print Camera 211646 emulator','Cadavre exquis · Vision Print Camera 211646 emulator')
h=h[:h.index('  <details>')]+h[h.index('  <details id="logbox">'):]
h=re.sub('<select id="prog".*?</select>','<select id="prog" hidden></select>',h)
h=re.sub('<button id="mute".*?</button>','',h)
h=h.replace('fire / enter','capture or change mode').replace('use, open / value -','print').replace('tap = next weapon, hold 0.65 s = menu, hold 3 s = power off','hold 1.5 s to turn off').replace('turn right / enter','language').replace('turn left / back','retake').replace('forward / up','zoom').replace('backward / down','zoom')
h=h.replace('In front of the camera:', '<strong id="lens">A · Portrait</strong>').replace('A made-up scene with boxes, cables and a striped board','Grace Hopper / Eileen Collins').replace('Test scene','Portraits A + B')
h=h.replace('<main>', '''<main><header><b>Cadavre exquis</b> <span>Jonathan Perret · emu-rs · 211646</span></header>''')
h=h.replace('<div class="paperscroll"', '<canvas id="proof" width="1" height="384" hidden></canvas><div class="paperscroll"')
a=h.index('  <div class="bar" id="scenebar"')
b=h.index('  <div class="bar">',a)
controls=h[a:b].replace('<button id="scenetest"', '<button id="single" hidden></button><button id="scenetest"')
h=(h[:a]+h[b:]).replace('</header>','</header>'+controls)
css=upstream('style.css').replace('url(camera.png)','var(--bodyPhoto)')+'''
#scenebar button{min-height:42px}
#scenecam{background:#ccff82;color:#13241a;font-weight:650}
#scenemsg{margin-bottom:10px}
header{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:8px 0;color:#a7b5bd}
header b{font-size:20px;color:white}
.camera.photo{margin:auto;width:min(94vw,max(360px,calc((100svh - 230px)*1.311)),840px)}
.paperbox{margin:0 auto 6px}.paperscroll{display:none}
#proof{aspect-ratio:auto;width:auto;height:auto;max-width:100%;max-height:42vh}
#proof[hidden]{display:none}
[hidden]{display:none!important}.bar,.note,details,header{max-width:850px;margin-left:auto;margin-right:auto}
'''
h=h.replace('<link rel="stylesheet" href="style.css">','<style>'+css+'</style>')
h=h.replace('</main>','''<details><summary>Cadavre exquis · '''+info['build_id']+''' · credits</summary>
<p>Jonathan Perret’s Vision Print Camera emulator. Web frontend 9dde170 adapted for this offline build. Original vpc.wasm from gh-pages 9157b18. The two example portraits switch when the firmware starts a sensor. Phone mode follows the two sensor choices. Local pictures and single-camera mode are optional. Printing is emulated. No USB access.</p>
<p>Examples · Grace Hopper (US Navy) and Eileen Collins (NASA).</p>
<pre>'''+html.escape((root/'LICENSE').read_text()+'\n'+(root/'appotech-sdk/LICENSE').read_text()+'\n'+(cam/'web/licenses.txt').read_text())+'</pre></details></main>')
assert '</script' not in code.lower()
camera=subprocess.check_output(['git','-C',root,'show','9157b18971857f6090b2dfb982505dfb84f486bb:camera.png'])
photo='data:image/png;base64,'+base64.b64encode(camera).decode()
h=h.replace('<script type="module" src="app.js"></script>','<img hidden id="bodyPhoto" alt="" src="'+photo+'"><script type="module">'+code+'</script>')
out.write_text(h)
