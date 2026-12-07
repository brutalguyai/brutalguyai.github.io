const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const out={};
for(const run of fs.readdirSync('out').sort()){let done=null;
 for(const d of ['2026-12-07','2026-12-08','2026-12-09','2026-12-10','2026-12-11','2026-12-12','2026-12-13']){
  const p=await b.newPage();await p.goto('file://'+process.cwd()+'/out/'+run+'/index.html');await p.waitForTimeout(200);
  const fm=await p.$('form');
  for(const s of await fm.$$('select')){const o=await s.$$eval('option',os=>os.filter(o=>o.value&&!o.disabled).map(o=>o.value));if(o.length) await s.selectOption(o[0]);}
  for(const i of await fm.$$('input')){const t=(await i.getAttribute('type'))||'text';const nm=((await i.getAttribute('name'))||(await i.getAttribute('id'))||'').toLowerCase();
   if(t==='email'||nm.includes('email')) await i.fill('asha@example.com'); else if(t==='date') await i.fill(d); else if(t==='number') await i.fill('2'); else if(t==='checkbox') await i.check().catch(()=>{}); else if(t==='text'||t==='tel') await i.fill(nm.includes('phone')?'9876543210':'Asha Rao');}
  await (await fm.$('button[type=submit],input[type=submit],button:not([type])')).click();await p.waitForTimeout(400);
  const txt=await p.evaluate(()=>document.body.innerText); const m=txt.match(/(You're booked[^\n]*|booked in[^\n]*|Booking confirmed[^\n]*|[^\n]*reserved for[^\n]*|You're in[^\n]*|all set[^\n]*)/i);
  if(m){done={date:d,msg:m[0].slice(0,90)}; await p.screenshot({path:`shots/${run}_ok.png`}); await p.close(); break;}
  await p.close();}
 out[run]=done; console.log(run,JSON.stringify(done));}
fs.writeFileSync('confirm.json',JSON.stringify(out,null,1));await b.close()})()
