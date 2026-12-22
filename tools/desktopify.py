#!/usr/bin/env python3
"""Turn the Slate web page into the Slate Screenwriter desktop page.

Usage: python3 tools/desktopify.py path/to/slate.html web/index.html

The source is the same single-file app that runs on claude.ai. This script
swaps the online-only parts for desktop ones:
  * fonts and the PDF library load from local files, so the app works offline
  * Save/Export open a normal Save dialog and write real files
  * Final Draft export writes a plain .fdx (no zip needed on desktop)
  * every change is mirrored to Documents/Slate Screenwriter/Slate library.json
    so scripts live in a real file and survive reinstalling the app
"""
import sys

src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()


def r(old, new, count=1):
    global s
    if old not in s:
        sys.exit('desktopify: could not find:\n' + old[:200])
    s = s.replace(old, new, count)


# Name
r('<title>Slate screenwriter</title>', '<title>Slate Screenwriter</title>')

# Local fonts
r('<link rel="preconnect" href="https://fonts.googleapis.com">\n', '')
r('<link href="https://fonts.googleapis.com/css2?family=Courier+Prime:ital,wght@0,400;0,700;1,400&family=Schibsted+Grotesk:wght@400;600;700&display=swap" rel="stylesheet">',
  '<link href="fonts/fonts.css" rel="stylesheet">')

# Local PDF library
r("await loadJs('https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js');",
  "await loadJs('vendor/jspdf.umd.min.js');")
r("toast('Couldn’t build the PDF. Check your connection and try again.')",
  "toast('Couldn’t build the PDF.')")

# Unzip fallback for older Mac WebKit without DecompressionStream (Word import)
r('<link href="fonts/fonts.css" rel="stylesheet">', '<link href="fonts/fonts.css" rel="stylesheet">\n<script src="vendor/fflate.min.js"></script>')

# Real files through the Save dialog
r("async function save(filename,data,label){\n try{await dl.save({filename,data});toast(label+' saved')}",
  """async function save(filename,data,label){
 const TA=window.__TAURI__;
 if(TA&&TA.dialog&&TA.fs){
  try{
   const path=await TA.dialog.save({defaultPath:filename});if(!path)return;
   if(typeof data==='string')await TA.fs.writeTextFile(path,data);
   else{const b=data instanceof Uint8Array?data:new Uint8Array(await (data instanceof Blob?data:new Blob([data])).arrayBuffer());await TA.fs.writeFile(path,b)}
   toast(label+' saved');
  }catch(e){console.error(e);toast('Couldn’t save the file. Try another folder.')}
  return;
 }
 if(!dl){try{const b=data instanceof Blob?data:new Blob([data]);const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=filename;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),4000);toast(label+' saved')}catch(e){toast('Couldn’t save the file.')}return}
 try{await dl.save({filename,data});toast(label+' saved')}""")

# Plain .fdx on desktop
r("if(k==='fdx')return save(fname()+'.zip',zip([{name:fname()+'.fdx',data:toFDX(s)}]),'Final Draft file');",
  "if(k==='fdx')return save(fname()+'.fdx',toFDX(s),'Final Draft file');")

# Downloads always work on desktop (and in a plain browser)
r("$('dlbtns').hidden=!dl;$('dlnote').hidden=!!dl;", "$('dlbtns').hidden=false;$('dlnote').hidden=true;")
r('<span>Zipped, opens in Final Draft</span>', '<span>Opens in Final Draft</span>')
r(" if(!dl)return;\n if(k==='fountain')", " if(k==='fountain')")

# Account page wording for desktop
r("if(!col){$('a-name').textContent='Not signed in';$('a-how').textContent='Scripts are saved on this device only.';av.textContent='?'}",
  "if(!col){$('a-name').textContent='Slate Screenwriter';$('a-how').textContent='Your scripts are saved on this computer, in Documents › Slate Screenwriter.';av.textContent='S'}")
r("$('a-sync').textContent=col?'On':'Off';", "$('a-sync').textContent=col?'On':'This computer';")
r('<b id="a-sync">—</b><span>sync</span>', '<b id="a-sync">—</b><span>saved on</span>')
r('<span>Removes every script and draft from this device and your account.</span>',
  '<span>Removes every script and draft from this computer.</span>')

# Library file mirror. Runs before the app script so a fresh install can
# restore from the file before the app reads its storage.
MIRROR = r"""<script>
(()=>{
 const TA=window.__TAURI__;if(!TA||!TA.fs)return;
 const DIR='Slate Screenwriter',FILE=DIR+'/Slate library.json';let BD=TA.fs.BaseDirectory.Document;
 const keys=()=>Object.keys(localStorage).filter(k=>k.startsWith('slate.'));
 let t=0,ready=false;
 async function write(){
  try{
   const data={app:'Slate Screenwriter',v:1,saved:new Date().toISOString(),store:Object.fromEntries(keys().map(k=>[k,localStorage.getItem(k)]))};
   if(!(await TA.fs.exists(DIR,{baseDir:BD})))await TA.fs.mkdir(DIR,{baseDir:BD,recursive:true});
   await TA.fs.writeTextFile(FILE+'.tmp',JSON.stringify(data),{baseDir:BD});
   await TA.fs.rename(FILE+'.tmp',FILE,{oldPathBaseDir:BD,newPathBaseDir:BD});
  }catch(e){console.error('library file',e)}
 }
 const later=()=>{if(!ready)return;clearTimeout(t);t=setTimeout(write,800)};
 const set=Storage.prototype.setItem,rm=Storage.prototype.removeItem;
 let restoring=false;
 Storage.prototype.setItem=function(k,v){if(restoring&&this===localStorage&&String(k).startsWith('slate.'))return;set.call(this,k,v);if(this===localStorage&&String(k).startsWith('slate.'))later()};
 Storage.prototype.removeItem=function(k){if(restoring&&this===localStorage&&String(k).startsWith('slate.'))return;rm.call(this,k);if(this===localStorage&&String(k).startsWith('slate.'))later()};
 addEventListener('pagehide',()=>{if(ready)write()});
 (async()=>{
  try{await TA.fs.exists(DIR,{baseDir:BD})}catch(e){BD=TA.fs.BaseDirectory.AppData;window.__slateLibInAppData=true}
  try{
   const fresh=!localStorage.getItem('slatedesk.init');
   if(fresh&&await TA.fs.exists(FILE,{baseDir:BD})){
    const j=JSON.parse(await TA.fs.readTextFile(FILE,{baseDir:BD}));
    if(j&&j.store&&j.store['slate.v1']){for(const k of keys())rm.call(localStorage,k);for(const[k,v]of Object.entries(j.store))if(k.startsWith('slate.')&&typeof v==='string')set.call(localStorage,k,v);set.call(localStorage,'slatedesk.init','1');restoring=true;location.reload();return}
   }
   set.call(localStorage,'slatedesk.init','1');
  }catch(e){console.error('library restore',e)}
  ready=true;write();
 })();
})();
</script>
"""
r('<script type="application/json" id="claude-artifacts-manifest">', MIRROR + '<script type="application/json" id="claude-artifacts-manifest">')

open(dst, 'w', encoding='utf-8').write(s)
print('wrote', dst, len(s), 'bytes')
