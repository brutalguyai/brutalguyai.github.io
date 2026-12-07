const {chromium}=require('playwright'); const fs=require('fs');
const hexes=f=>[...new Set((fs.readFileSync(f,'utf8').match(/#[0-9a-fA-F]{6}\b/g)||[]).map(h=>h.toLowerCase()))];
const tok={airbnb:hexes('airbnb.DESIGN.md'),'linear.app':hexes('linear.app.DESIGN.md')};
const rgb2hex=s=>{const m=s.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?/); if(!m) return null; if(m[4]!==undefined&&+m[4]===0) return null; return '#'+[1,2,3].map(i=>(+m[i]).toString(16).padStart(2,'0')).join('')};
const dist=(a,b)=>{const p=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));const x=p(a),y=p(b);return Math.hypot(x[0]-y[0],x[1]-y[1],x[2]-y[2])};
(async()=>{const br=await chromium.launch(); const res={};
for(const run of fs.readdirSync('out').sort()){
  const page=await br.newPage({viewport:{width:1280,height:900}});
  const errs=[]; page.on('pageerror',e=>errs.push(e.message)); page.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
  await page.goto('file://'+process.cwd()+'/out/'+run+'/index.html'); await page.waitForTimeout(500);
  await page.screenshot({path:`shots/${run}_desk.png`}); await page.screenshot({path:`shots/${run}_full.png`,fullPage:true});
  const info=await page.evaluate(()=>{const cols={};let n=0;for(const el of document.querySelectorAll('body *')){const r=el.getBoundingClientRect(); if(r.width<2||r.height<2) continue; const cs=getComputedStyle(el); if(cs.visibility==='hidden'||cs.display==='none') continue; const area=r.width*r.height;
    for(const p of ['color','backgroundColor','borderTopColor']){const v=cs[p]; if(p==='borderTopColor'&&cs.borderTopWidth==='0px') continue; if(p==='color'&&!el.childNodes.length) continue; cols[v]=(cols[v]||0)+(p==='backgroundColor'?area:1)}}
    const h1=document.querySelector('h1'); const f=getComputedStyle(h1||document.body).fontFamily; const first=f.split(',')[0].replace(/["']/g,'').trim();
    return {cols, h1font:f, first, firstAvail: document.fonts.check('16px "'+first+'"') && [...document.fonts].length>=0, bodyfont:getComputedStyle(document.body).fontFamily, classes: document.body.innerText.match(/\b\d{1,2}[:.]\d{2}\s?(AM|PM|am|pm)?/g)?.length||0, rupee:(document.body.innerText.match(/₹\s?[\d,]+/g)||[]).length, title:(h1||{}).innerText}});
  // font real availability: compare width with fallback
  info.fontRendered = await page.evaluate(f=>{const c=document.createElement('canvas').getContext('2d');const t='Book a class 1234 Stillwater';c.font='40px "'+f+'", monospace';const a=c.measureText(t).width;c.font='40px monospace';const b=c.measureText(t).width;return Math.abs(a-b)>0.5},info.first);
  // form test
  let form={};
  try{ const fm=await page.$('form'); if(fm){ await fm.evaluate(f=>f.scrollIntoView());
     const btn=await fm.$('button[type=submit],input[type=submit],button:not([type])'); const before=await page.evaluate(()=>document.body.innerText.length);
     await btn.click(); await page.waitForTimeout(300); form.emptyBlocked = await page.evaluate(()=>!/(confirm|booked|see you|thank)/i.test(document.body.innerText.slice(-4000)) );
     for(const i of await fm.$$('input')){const t=(await i.getAttribute('type'))||'text'; const nm=((await i.getAttribute('name'))||(await i.getAttribute('id'))||'').toLowerCase();
       if(t==='email') await i.fill('asha@example.com'); else if(t==='date'){await i.fill('2026-12-10')} else if(t==='number') await i.fill('2'); else if(t==='checkbox'){await i.check().catch(()=>{})} else if(t==='text'||t==='tel') await i.fill(nm.includes('phone')?'9876543210':'Asha Rao');}
     for(const s of await fm.$$('select')){const o=await s.$$eval('option',os=>os.map(o=>o.value).filter(v=>v)); if(o.length) await s.selectOption(o[0]);}
     await btn.click(); await page.waitForTimeout(500);
     form.confirmShown=await page.evaluate(()=>/(confirm|booked|booking request|see you|thank|reserved|you're in|all set)/i.test(document.body.innerText));
     await page.screenshot({path:`shots/${run}_form.png`});
  }else form.noform=true}catch(e){form.err=e.message.slice(0,120)}
  const brand=run.split('_')[0]; const all=Object.entries(info.cols).map(([c,w])=>[rgb2hex(c),w]).filter(x=>x[0]);
  const uniq=[...new Set(all.map(x=>x[0]))];
  let comp={};
  for(const b of ['airbnb','linear.app']){const T=tok[b]; const inT=uniq.filter(h=>T.some(t=>dist(t,h)<=6)); comp[b]={uniq:uniq.length,inTokens:inT.length,pct:Math.round(100*inT.length/uniq.length)}}
  const src=fs.readFileSync('out/'+run+'/index.html','utf8'); const srcHex=[...new Set((src.match(/#[0-9a-fA-F]{6}\b/g)||[]).map(h=>h.toLowerCase()))];
  const mob=await br.newPage({viewport:{width:390,height:844},deviceScaleFactor:2}); await mob.goto('file://'+process.cwd()+'/out/'+run+'/index.html'); await mob.waitForTimeout(400);
  const overflow=await mob.evaluate(()=>document.documentElement.scrollWidth>window.innerWidth+1); await mob.screenshot({path:`shots/${run}_mob.png`}); await mob.close();
  const log=JSON.parse(fs.readFileSync('out/'+run+'/log.json'));
  res[run]={brand,uniqColors:uniq.length,comp,srcHex:srcHex.length,srcHexInBrand: brand!=='plain'? srcHex.filter(h=>tok[brand].includes(h)).length:null,
    h1font:info.h1font, firstFont:info.first, fontRendered:info.fontRendered, times:info.classes, rupee:info.rupee, form, errs:errs.slice(0,3), mobileOverflow:overflow,
    usage:log.usage, secs:log.secs, title:info.title};
  await page.close(); console.log(run, JSON.stringify(res[run]).slice(0,600));
}
fs.writeFileSync('measure.json',JSON.stringify(res,null,1)); await br.close();})();
