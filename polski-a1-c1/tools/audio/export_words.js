const {chromium}=require('playwright');
(async()=>{
 const b=await chromium.launch(); const p=await b.newPage();
 await p.goto('file://'+require('path').resolve(__dirname,'../../index.html')); await p.waitForTimeout(1500);
 const r=await p.evaluate(()=>{
   const seen=new Set(), out=[];
   for(const d of DECKS){ const ws=[];
     for(const w0 of d.w){ const w={p:w0[0],k:w0[1]}; const key=w.p; if(seen.has(key))continue; seen.add(key);
       const ex=wkEx(w); ws.push({p:wkPlText(w),k:wkKoText(w),ex:ex?{pl:ex.pl,ko:ex.ko}:null}); }
     out.push({id:d.id,title:d.ko,pl:d.pl,level:d.lv,n:ws.length,words:ws}); }
   return out; });
 require('fs').writeFileSync('tts/words.json',JSON.stringify(r));
 const lv={}; r.forEach(d=>lv[d.level]=(lv[d.level]||0)+d.n); console.log(lv, r.length, JSON.stringify(r[0]).slice(0,600));
 await b.close(); })();
