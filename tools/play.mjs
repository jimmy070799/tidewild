// needs Playwright: npm i playwright, or set PLAYWRIGHT_DIR to a folder that has it (1.60 for WebKit on macOS 14; 1.62 hangs)
// usage: import {open} from play.mjs ; serves a folder and drives Chromium with real GPU
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const { chromium, webkit } = createRequire(process.env.PLAYWRIGHT_DIR ? path.resolve(process.env.PLAYWRIGHT_DIR)+'/' : import.meta.url)('playwright');
const MIME={'.html':'text/html','.css':'text/css','.js':'text/javascript','.mjs':'text/javascript','.glb':'model/gltf-binary','.mp3':'audio/mpeg','.png':'image/png','.jpg':'image/jpeg','.webp':'image/webp','.json':'application/json'};
export function serve(dir){ return new Promise(r=>{ const s=http.createServer((q,a)=>{ let p=decodeURIComponent(q.url.split('?')[0]); if(p.endsWith('/'))p+='index.html'; const f=path.join(dir,p); if(!path.resolve(f).startsWith(path.resolve(dir))||!fs.existsSync(f)){a.writeHead(404);return a.end();} a.writeHead(200,{'content-type':MIME[path.extname(f)]||'application/octet-stream','cache-control':'no-store','content-length':fs.statSync(f).size}); fs.createReadStream(f).pipe(a); }).listen(0,'127.0.0.1',()=>r({url:`http://127.0.0.1:${s.address().port}/`,close:()=>s.close()})); }); }
export async function open(dirOrUrl,{phone=false,engine='chromium',query='',landscape=false}={}){
  const srv=/^http/.test(dirOrUrl)?{url:dirOrUrl,close(){}}:await serve(dirOrUrl);
  const b=await (engine==='webkit'?webkit.launch():chromium.launch({channel:'chromium',args:['--use-angle=metal','--enable-gpu','--ignore-gpu-blocklist','--mute-audio']}));
  const vp=phone?(landscape?{width:844,height:390}:{width:390,height:844}):{width:1280,height:800};
  const ctx=await b.newContext({viewport:vp,deviceScaleFactor:phone?2:1,hasTouch:phone,isMobile:phone&&engine!=='firefox'});
  const page=await ctx.newPage(); const errs=[];
  page.on('console',m=>{ if(m.type()==='error'||(m.type()==='warning'&&/shader|WebGL|THREE/i.test(m.text()))) errs.push(m.type()+': '+m.text().slice(0,400)); });
  page.on('pageerror',e=>errs.push('PAGEERROR '+e.message)); page.on('requestfailed',r=>errs.push('REQFAIL '+r.url()+' '+r.failure()?.errorText)); page.on('response',r=>{ if(r.status()>=400) errs.push(r.status()+' '+r.url()); });
  await page.goto(srv.url+query,{waitUntil:'load'});
  return {page,errs,ctx,close:async()=>{ await b.close(); srv.close(); }};
}
// frames per second measured over ms
export const fps=(page,ms=3000)=>page.evaluate(ms=>new Promise(r=>{ let n=0,t0=performance.now(); const f=()=>{ n++; performance.now()-t0<ms?requestAnimationFrame(f):r(+(n*1000/(performance.now()-t0)).toFixed(1)); }; requestAnimationFrame(f); }),ms);
