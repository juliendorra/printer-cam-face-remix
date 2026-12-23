const french=navigator.language.startsWith("fr"),tr=(fr,en)=>french?fr:en;
let waiting=false,opening=0,streamLens=-1,oneCamera=false,reviewing=false;
function sceneSay(s){$("scenemsg").textContent=s;$("scenemsg").hidden=!s}
function sceneStop(){
    ++opening;waiting=false;streamLens=-1;
    if(sceneStream)sceneStream.getTracks().forEach(t=>t.stop());
    sceneStream=null;sceneVideo.srcObject=null;
}
function sceneSetup(){ $("scenebar").hidden=false;sceneShow() }
function sceneShow(){
    for(const [id,name] of [["scenecam","camera"],["scenetest","test"],["scenepic","picture"]])
        $(id).setAttribute("aria-pressed",sceneSource===name);
    $("scenecam").textContent=sceneSource==="camera"&&sceneStream?tr("Arrêter","Stop camera"):tr("Activer les caméras","Use phone cameras");
}
function examples(){
    sceneStop();sceneSource="test";sceneLast=-1000;sceneSay("");sceneShow();
    $("single").hidden=true;
}
async function sceneCamera(any=false){
    sceneStop();sceneSource="camera";waiting=true;oneCamera=any;
    $("single").hidden=true;
    const token=opening,requested=lens,mode=requested?"user":"environment";
    sceneSay(requested?tr("Ouverture de la caméra avant…","Opening selfie camera…"):tr("Ouverture de la caméra arrière…","Opening rear camera…"));
    sceneShow();
    try{
        const video={width:{ideal:640},height:{ideal:480}};
        if(!any)video.facingMode={exact:mode};
        const stream=await navigator.mediaDevices.getUserMedia({video,audio:false});
        if(token!==opening){stream.getTracks().forEach(t=>t.stop());return}
        sceneStream=stream;streamLens=requested;
        const track=stream.getVideoTracks()[0],setting=track.getSettings?.().facingMode;
        if(!any&&setting&&setting!==mode)throw Error("wrong facing mode");
        track.onended=()=>{if(token===opening)pauseCamera()};
        sceneVideo.srcObject=stream;await sceneVideo.play();
        if(token!==opening)return;
        waiting=false;sceneLast=-1000;sceneFeed(true);sceneShow();
        sceneSay(tr("Attendez l’ovale vert, puis touchez le déclencheur du haut.","Wait for the green oval, then tap the shutter on top."));
    }catch(error){
        if(token!==opening)return;
        sceneStop();waiting=true;sceneShow();$("single").hidden=any||error.name==="NotAllowedError";
        sceneSay(error.name==="NotAllowedError"?tr("Autorisez la caméra puis réessayez.","Allow camera access, then try again."):
            tr("Objectif indisponible. Réessayez ou choisissez une autre source.","Lens unavailable. Retry or select another source."));
    }
}
function pauseCamera(){
    if(sceneSource!=="camera")return;
    sceneStop();waiting=!reviewing;sceneShow();
    sceneSay(tr("Caméra arrêtée. Touchez Activer pour reprendre.","Camera paused. Tap Use phone cameras to resume."));
}
function sceneEvent(text){
    for(const m of text.matchAll(/S([01]): start|EXQUIS review|EXQUIS side 1 auto|EXQUIS mode [0-2]/g)){
        if(m[1]!=null){
            const ended=reviewing;
            reviewing=false;selectLens(+m[1]);
            if(ended && sceneSource==="camera"){pauseCamera();continue}
            if(sceneSource==="camera" && streamLens!==lens && !document.hidden)sceneCamera(oneCamera);
        }else{
            reviewing=true;
            if(sceneSource==="camera"){sceneStop();sceneShow()}
            sceneSay(tr("Déclencheur pour changer de montage. Bouton imprimante pour imprimer.","Shutter to change the mix. Press the printer button to print."));
        }
    }
}
function sceneFeed(force){
    if(!vpc||!running||waiting)return;
    const now=performance.now();
    if(!force&&(sceneSource==="test"?sceneLast>=0:now-sceneLast<66))return;
    if(sceneSource==="camera"&&(!sceneStream||sceneVideo.readyState<2||!sceneVideo.videoWidth))return;
    sceneLast=now;
    // The emulated selfie sensor already applies the horizontal reflection.
    if(sceneSource==="camera")sceneCover(sceneVideo,sceneVideo.videoWidth,sceneVideo.videoHeight,false);
    else if(sceneSource==="picture"&&scenePicture)sceneCover(scenePicture,scenePicture.width,scenePicture.height,false);
    else {sceneTest();return}
    const rgba=sceneContext.getImageData(0,0,640,480).data,luma=new Uint8Array(640*480);
    for(let i=0,j=0;i<luma.length;++i,j+=4)luma[i]=(77*rgba[j]+150*rgba[j+1]+29*rgba[j+2])>>8;
    vpc.setScene(luma);
}
$("scenecam").addEventListener("click",()=>{
    $("scenecam").blur();
    if(sceneStream){pauseCamera();return}
    if(reviewing){sceneSay(tr("Retour pour reprendre la photo ou Redémarrer pour recommencer.","Press Back to retake or Restart for a new pair."));return}
    sceneCamera(false);
});
$("single").addEventListener("click",()=>sceneCamera(true));
$("scenetest").addEventListener("click",examples);
$("scenepic").addEventListener("click",()=>{$("scenepic").blur();$("scenefile").click()});
$("scenefile").addEventListener("change",async()=>{
    const file=$("scenefile").files[0];if(!file)return;
    try{scenePicture=await createImageBitmap(file);sceneStop();sceneSource="picture";sceneSay("");sceneShow()}
    catch(e){sceneSay(tr("Image illisible.","Cannot read image."))}
});
document.addEventListener("visibilitychange",()=>{if(document.hidden)pauseCamera()});
$("single").textContent=tr("Caméra disponible","Use available camera");
$("scenepic").textContent=tr("Photo…","Picture…");
$("restart2").textContent=tr("Redémarrer","Restart");
$("savepaper").textContent=tr("Enregistrer","Save PNG");
$("tear").textContent=tr("Détacher","Tear off");
