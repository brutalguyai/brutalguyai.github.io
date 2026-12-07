const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const out={};
for(const run of fs.readdirSync('out').sort()){const p=await b.newPage({viewport:{width:1280,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('file://'+process.cwd()+'/out/'+run+'/index.html');await p.waitForTimeout(300);
const vis=()=>p.evaluate(()=>[...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect();const cs=getComputedStyle(e);return r.width>0&&r.height>0&&cs.visibility!=='hidden'&&cs.display!=='none'&&+cs.opacity>0.05&&e.children.length===0}).map(e=>e.innerText).join('\n'));
const fm=await p.$('form');const btn=await fm.$('button[type=submit],input[type=submit],button:not([type])');
const t0=await vis();
async function fill(email){const fm=await p.$("form");for(const i of await fm.$$('input')){const t=(await i.getAttribute('type'))||'text';const nm=((await i.getAttribute('name'))||(await i.getAttribute('id'))||'').toLowerCase();
 if(t==='email'||nm.includes('email')) await i.fill(email); else if(t==='date') await i.fill('2026-12-10'); else if(t==='number') await i.fill('2'); else if(t==='checkbox') await i.check().catch(()=>{}); else if(t==='text'||t==='tel') await i.fill(nm.includes('phone')?'9876543210':'Asha Rao');}
 for(const s of await (await p.$('form')).$$('select')){const o=await s.$$eval('option',os=>os.filter(o=>o.value&&!o.disabled).map(o=>o.value));if(o.length) await s.selectOption(o[0]);}}
const newText=async()=>{const t=await vis();return t.split('\n').filter(l=>l.trim()&&!t0.includes(l)).join(' / ').slice(0,200)};
await btn.click();await p.waitForTimeout(300);const empty=await newText();
await fill('asha@');await btn.click();await p.waitForTimeout(300);const bad=await newText();
await p.reload();await p.waitForTimeout(300);const fm2=await p.$('form');
await fill('asha@example.com');await (await p.$('form')).$('button[type=submit],input[type=submit],button:not([type])').then(x=>x.click());await p.waitForTimeout(500);const good=await newText();
out[run]={empty,bad,good,errs};console.log(run,JSON.stringify(out[run]));await p.close()}
fs.writeFileSync('validate.json',JSON.stringify(out,null,1));await b.close()})()
