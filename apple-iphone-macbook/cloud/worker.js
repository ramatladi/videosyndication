const FIRST_POST = {"id": "amj001", "title": "Dermalogica Breakout Clearing Foaming Wash: what's in it and how to use it #shorts", "description": "What's in Dermalogica's Breakout Clearing Foaming Wash, and how Dermalogica says to use it.\n\nWe earn a commission if you buy through our link.\n\n\u2022 Active ingredient: salicylic acid 0.5%\n\u2022 8 botanicals including tea tree, lavender and camellia, plus orange peel extract\n\u2022 Morning and night: a pea-sized amount lathered in wet hands, on face, neck, chest or back; avoid the eyes; rinse with warm water\n\u2022 Patch test first if you have a known sensitivity to an ingredient\n\nProduct information from Dermalogica South Africa's product page (checked 4 Nov 2026). General product information, not medical advice. For severe or painful acne, see a doctor or pharmacist.\n\nShop: https://acnemedicine.co.za/\n\n#skincare #dermalogica #salicylicacid", "tags": ["dermalogica", "breakout clearing foaming wash", "salicylic acid", "skincare", "cleanser", "johannesburg"], "privacy": "public", "short": true, "contains_synthetic_media": false, "category_id": "26", "language": "en", "publish_at": null, "paid_promotion": true};
const CHANNEL = 'UCtwhnWNVzoS6MR0SkvZIDHQ';
const PROJECT = 'globalnewsflix-video';
const SCOPES = ['https://www.googleapis.com/auth/youtube.upload','https://www.googleapis.com/auth/youtube.readonly'];
const encoder = new TextEncoder();
const MAX_MEDIA = 90 * 1024 * 1024;
const headers = {'Cache-Control':'no-store','Referrer-Policy':'no-referrer','X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY','Strict-Transport-Security':'max-age=31536000'};
class SafeError extends Error { constructor(message,status=400){super(message);this.status=status;} }
const b64 = bytes => btoa(String.fromCharCode(...new Uint8Array(bytes))).replaceAll('+','-').replaceAll('/','_').replaceAll('=','');
const un64 = s => Uint8Array.from(atob(s.replaceAll('-','+').replaceAll('_','/')),c=>c.charCodeAt(0));
const random = () => b64(crypto.getRandomValues(new Uint8Array(32)));
const digest = s => crypto.subtle.digest('SHA-256',encoder.encode(s));
const hash = async s => b64(await digest(s));
async function equal(a,b){return crypto.subtle.timingSafeEqual(await digest(a),await digest(b));}
async function key(env){return crypto.subtle.importKey('raw',un64(env.VAULT_KEY),'AES-GCM',false,['encrypt','decrypt']);}
export async function seal(env,value){const iv=crypto.getRandomValues(new Uint8Array(12));const data=await crypto.subtle.encrypt({name:'AES-GCM',iv},await key(env),encoder.encode(JSON.stringify(value)));return b64(iv)+'.'+b64(data);}
export async function unseal(env,value){const [iv,data]=value.split('.');return JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({name:'AES-GCM',iv:un64(iv)},await key(env),un64(data))));}
const json = (data,status=200,extra={}) => Response.json(data,{status,headers:{...headers,...extra}});
const cookie = (name,value,age) => `${name}=${value}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=${age}`;
const getCookie = (r,name) => (r.headers.get('cookie')||'').split(';').map(x=>x.trim()).find(x=>x.startsWith(name+'='))?.slice(name.length+1);
async function session(r,env){try{const s=await unseal(env,getCookie(r,'__Host-amj')||'');if(s.expires>Date.now())return s;}catch{}return null;}
async function boundedJSON(r){if(Number(r.headers.get('content-length'))>24000)throw new SafeError('Request too large',413);const reader=r.body?.getReader();let total=0,parts=[];if(!reader)throw new SafeError('Missing request');for(;;){const {done,value}=await reader.read();if(done)break;total+=value.length;if(total>24000){await reader.cancel();throw new SafeError('Request too large',413);}parts.push(value);}const bytes=new Uint8Array(total);let off=0;for(const p of parts){bytes.set(p,off);off+=p.length;}try{return JSON.parse(new TextDecoder().decode(bytes));}catch{throw new SafeError('Invalid JSON');}}
async function readVault(env,name){const row=await env.DB.prepare('SELECT value FROM vault WHERE name=?').bind(name).first();return row?unseal(env,row.value):null;}
async function writeVault(env,name,value){await env.DB.prepare('INSERT INTO vault(name,value) VALUES(?,?) ON CONFLICT(name) DO UPDATE SET value=excluded.value').bind(name,await seal(env,value)).run();}
export function validateConfig(data,origin){const c=data.web;if(!c||data.installed)throw new SafeError('Choose a Web application JSON. The Desktop JSON cannot use a hosted callback.');if(c.project_id!==PROJECT||!c.client_id?.endsWith('.apps.googleusercontent.com')||typeof c.client_secret!=='string'||!c.client_secret)throw new SafeError('Use a Web client from globalnewsflix-video.');if(!c.redirect_uris?.includes(origin+'/oauth/callback'))throw new SafeError('Register the exact callback address shown above in Google Cloud, then download the Web client JSON.');return {client_id:c.client_id,client_secret:c.client_secret};}
export function validateJob(j){if(!/^[a-z0-9][a-z0-9_-]{2,40}$/.test(j.id))throw new SafeError('Invalid post ID');if(typeof j.title!=='string'||!j.title.trim()||j.title.length>100||/[<>]/.test(j.title))throw new SafeError('Title must be 1–100 characters without angle brackets');if(typeof j.description!=='string'||!j.description.trim()||encoder.encode(j.description).length>5000)throw new SafeError('Description must be 1–5000 bytes');if(!['public','unlisted','private'].includes(j.privacy))throw new SafeError('Choose a visibility');if(typeof j.paid_promotion!=='boolean'||typeof j.contains_synthetic_media!=='boolean')throw new SafeError('Specify promotion and synthetic-media flags');if(j.paid_promotion&&!/earn a commission/i.test(j.description))throw new SafeError('Include the commission disclosure in the description');if(j.tags&&(!Array.isArray(j.tags)||j.tags.some(x=>typeof x!=='string')||j.tags.join(',').length>400))throw new SafeError('Invalid tags');return {...j,category_id:'26',tags:j.tags||[]};}
async function google(url,options={}){const res=await fetch(url,{...options,redirect:'manual',signal:options?.signal??AbortSignal.timeout(30000)});if(!res.ok)throw new SafeError('Google request failed (HTTP '+res.status+'). Reconnect or check the publishing status.',502);return res.json();}
async function channel(token){const d=await google('https://www.googleapis.com/youtube/v3/channels?part=id,snippet&mine=true',{headers:{Authorization:'Bearer '+token}});if(d.items?.length!==1||d.items[0].id!==CHANNEL)throw new SafeError('Wrong YouTube channel. Choose Acne Medicine Johannesburg; no connection was saved.',403);return d.items[0];}
async function access(env){const [c,t]=await Promise.all([readVault(env,'config'),readVault(env,'youtube')]);if(!c||!t)throw new SafeError('Connect YouTube first',409);const d=await google('https://oauth2.googleapis.com/token',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({...c,grant_type:'refresh_token',refresh_token:t.refresh_token})});if(!d.access_token)throw new SafeError('Google did not return an access token',502);await channel(d.access_token);return d.access_token;}
async function updateJob(env,id,status,note=null){await env.DB.prepare('UPDATE jobs SET status=?,note=?,updated=? WHERE id=?').bind(status,note,Date.now(),id).run();}
async function verifyJob(env,j,token){const data=await google('https://www.googleapis.com/youtube/v3/videos?part=snippet,status,paidProductPlacementDetails&id='+encodeURIComponent(j.video_id),{headers:{Authorization:'Bearer '+token}});const v=data.items?.[0];if(!v)return;const want=JSON.parse(j.metadata);if(v.snippet.channelId!==CHANNEL||['failed','rejected','deleted'].includes(v.status.uploadStatus))return updateJob(env,j.id,'NEEDS_REVIEW','Channel or processing validation failed');if(v.status.privacyStatus!==want.privacy||Boolean(v.paidProductPlacementDetails?.hasPaidProductPlacement)!==want.paid_promotion)return updateJob(env,j.id,'NEEDS_REVIEW','Visibility or paid-promotion setting differs; inspect YouTube Studio');if(v.status.uploadStatus==='processed')await updateJob(env,j.id,'VERIFIED');}
export async function tick(env){
  // Claim at most one job. Interrupted uploads never restart automatically.
  await env.DB.prepare("UPDATE jobs SET status='NEEDS_REVIEW',note='Interrupted upload; inspect YouTube before retrying',updated=? WHERE status='UPLOADING' AND updated<?").bind(Date.now(),Date.now()-3600000).run();
  if(!await readVault(env,'youtube'))return;
  const token=await access(env);
  const pending=await env.DB.prepare("SELECT * FROM jobs WHERE status='PROCESSING' LIMIT 5").all();
  for(const j of pending.results)await verifyJob(env,j,token);
  // Require a verified unlisted test before any public post.
  const test=await env.DB.prepare("SELECT id FROM jobs WHERE status='VERIFIED' AND kind='test' LIMIT 1").first();
  const j=await env.DB.prepare("UPDATE jobs SET status='UPLOADING',updated=? WHERE id=(SELECT id FROM jobs WHERE status='QUEUED' AND due<=? AND (kind='test' OR ?=1) ORDER BY due LIMIT 1) AND status='QUEUED' RETURNING *").bind(Date.now(),Date.now(),test?1:0).first();
  if(!j)return;
  try{
    const item=JSON.parse(j.metadata), obj=await env.MEDIA.get(j.media_key);
    if(!obj)throw new SafeError('Video file is missing');
    const resource={snippet:{title:item.title,description:item.description,tags:[...item.tags,'amjref'+j.id],categoryId:'26',defaultLanguage:'en'},status:{privacyStatus:item.privacy,selfDeclaredMadeForKids:false,containsSyntheticMedia:item.contains_synthetic_media},paidProductPlacementDetails:{hasPaidProductPlacement:item.paid_promotion}};
    const start=await fetch('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status,paidProductPlacementDetails',{method:'POST',headers:{Authorization:'Bearer '+token,'Content-Type':'application/json','X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':String(obj.size)},body:JSON.stringify(resource),redirect:'manual',signal:AbortSignal.timeout(30000)});
    if(!start.ok)throw new SafeError('YouTube refused upload session (HTTP '+start.status+')');
    const location=start.headers.get('location');const sessionURL=new URL(location||'https://invalid');if(sessionURL.protocol!=='https:'||sessionURL.hostname!=='www.googleapis.com')throw new SafeError('Unexpected Google upload destination');
    await env.DB.prepare('UPDATE jobs SET upload_session=?,updated=? WHERE id=?').bind(await seal(env,location),Date.now(),j.id).run();
    const sent=await fetch(location,{method:'PUT',headers:{'Content-Type':'video/mp4','Content-Length':String(obj.size)},body:obj.body,redirect:'manual',signal:AbortSignal.timeout(180000)});
    if(!sent.ok)throw new SafeError('Upload needs review (HTTP '+sent.status+'); it will not be repeated automatically');
    const result=await sent.json();if(!/^[A-Za-z0-9_-]{11}$/.test(result.id))throw new SafeError('No valid YouTube video ID returned');
    await env.DB.prepare("UPDATE jobs SET status='PROCESSING',video_id=?,updated=? WHERE id=?").bind(result.id,Date.now(),j.id).run();
  }catch(e){await updateJob(env,j.id,'NEEDS_REVIEW',e instanceof SafeError?e.message:'Upload interrupted; inspect YouTube before retrying');}
}
async function handle(r,env){
  const u=new URL(r.url), path=u.pathname;
  if(path==='/apple-iphone-macbook'||path==='/apple-iphone-macbook/connect'||(path==='/oauth/callback'&&u.searchParams.get('state')?.startsWith('aip.')))return aipConnect(r,env,u);
  if(path==='/usa-personal-economics'||path==='/usa-personal-economics/connect'||(path==='/oauth/callback'&&u.searchParams.get('state')?.startsWith('usec.')))return usecConnect(r,env,u);
  if(path==='/mercedes-benz'||path==='/mercedes-benz/connect'||(path==='/oauth/callback'&&u.searchParams.get('state')?.startsWith('mbz.')))return mbzConnect(r,env,u);
  if(path==='/everything-labs'||path==='/everything-labs/connect'||(path==='/oauth/callback'&&u.searchParams.get('state')?.startsWith('eul.')))return eulConnect(r,env,u);
  if(path==='/academy-of-kingdoms'||path==='/academy-of-kingdoms/connect'||(path==='/oauth/callback'&&u.searchParams.get('state')?.startsWith('aok.')))return aokConnect(r,env,u);
  if(path==='/we-are-all-animals'||path==='/we-are-all-animals/connect'||(path==='/oauth/callback'&&u.searchParams.get('state')?.startsWith('waa.')))return waaConnect(r,env,u);
  if(path==='/quantum'||path==='/quantum/connect'||(path==='/oauth/callback'&&u.searchParams.get('state')?.startsWith('qcy.')))return qcyConnect(r,env,u);
  if(path==='/covalenta'||path==='/covalenta/connect'||path==='/covalenta/token'||(path==='/oauth/callback'&&u.searchParams.get('state')?.startsWith('cov.')))return covConnect(r,env,u);
  if(path==='/rtl'||path==='/rtl/connect'||(path==='/oauth/callback'&&u.searchParams.get('state')?.startsWith('rtl.')))return rtlConnect(r,env,u);
  if(path==='/tte'||path==='/tte/connect'||(path==='/oauth/callback'&&u.searchParams.get('state')?.startsWith('tte.')))return tteConnect(r,env,u);
  if(path==='/health')return json({ok:true,channel:CHANNEL,version:'1.0.0'});
  if(path==='/'&&r.method==='GET')return page();
  if(path==='/app.js'&&r.method==='GET')return new Response(APP,{headers:{...headers,'Content-Type':'text/javascript'}});
  if(r.method!=='GET'&&r.headers.get('origin')!==u.origin)throw new SafeError('Origin rejected',403);
  if(path==='/session'&&r.method==='POST'){
    const d=await boundedJSON(r);if(typeof d.key!=='string'||!await equal(d.key,env.ADMIN_TOKEN))throw new SafeError('Invalid access link',401);
    return json({ok:true},200,{'Set-Cookie':cookie('__Host-amj',await seal(env,{id:random(),expires:Date.now()+86400000}),86400)});
  }
  const owner=await session(r,env);if(!owner)throw new SafeError('Open your private access link to sign in',401);
  if(path==='/launch'&&r.method==='GET')return launchPage(env);
  if(path.startsWith('/launch/start/')&&r.method==='POST')return launchStart(env,u.origin,owner,path.slice('/launch/start/'.length));
  if(path.startsWith('/launch/v2/start/')&&r.method==='POST')return launch2Start(env,u.origin,owner,path.slice('/launch/v2/start/'.length));
  if(path==='/status'&&r.method==='GET'){const c=await readVault(env,'config'),t=await readVault(env,'youtube');const jobs=await env.DB.prepare('SELECT id,status,video_id,note,due,kind FROM jobs ORDER BY created DESC LIMIT 50').all();return json({configured:!!c,connected:!!t,channel:CHANNEL,channelTitle:t?.title,callback:u.origin+'/oauth/callback',jobs:jobs.results});}
  if(path==='/draft'&&r.method==='GET')return json(FIRST_POST);
  if(path==='/config'&&r.method==='POST'){if(await readVault(env,'youtube'))throw new SafeError('A channel is already connected; configuration is locked',409);const c=validateConfig(await boundedJSON(r),u.origin);await writeVault(env,'config',c);return json({ok:true});}
  if(path==='/oauth/start'&&r.method==='POST'){
    const c=await readVault(env,'config');if(!c)throw new SafeError('Upload the Web client JSON first',409);
    const state=random(),verifier=random();await env.DB.prepare('DELETE FROM oauth_states WHERE expires<?').bind(Date.now()).run();
    await env.DB.prepare('INSERT INTO oauth_states(state,owner,verifier,client,expires) VALUES(?,?,?,?,?)').bind(await hash(state),await hash(owner.id),await seal(env,verifier),c.client_id,Date.now()+600000).run();
    const params=new URLSearchParams({client_id:c.client_id,redirect_uri:u.origin+'/oauth/callback',response_type:'code',scope:SCOPES.join(' '),state,code_challenge:await hash(verifier),code_challenge_method:'S256',access_type:'offline',prompt:'consent select_account'});
    return json({url:'https://accounts.google.com/o/oauth2/v2/auth?'+params});
  }
  if(path==='/oauth/callback'&&r.method==='GET'){
    const state=u.searchParams.get('state')||'';
    const row=await env.DB.prepare('DELETE FROM oauth_states WHERE state=? AND owner=? AND expires>? RETURNING *').bind(await hash(state),await hash(owner.id),Date.now()).first();
    if(!row)throw new SafeError('Sign-in expired or was already used. Start again.',403);
    if(u.searchParams.has('error'))throw new SafeError('Google sign-in was cancelled. No connection changed.');
    const c=await readVault(env,'config');if(c.client_id!==row.client)throw new SafeError('Configuration changed. Start sign-in again.');
    const token=await google('https://oauth2.googleapis.com/token',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({...c,grant_type:'authorization_code',code:u.searchParams.get('code')||'',redirect_uri:u.origin+'/oauth/callback',code_verifier:await unseal(env,row.verifier)})});
    if(state.startsWith('launch.'))return scheduleLaunch(env,state,token);
    if(state.startsWith('launch2.'))return scheduleLaunch2(env,state,token);
    if(!token.refresh_token||!SCOPES.every(s=>(token.scope||'').split(' ').includes(s)))throw new SafeError('Both YouTube permissions and offline access are required. Start sign-in again.');
    const ch=await channel(token.access_token);await writeVault(env,'youtube',{refresh_token:token.refresh_token,title:ch.snippet.title,connected:Date.now()});
    return new Response(null,{status:303,headers:{...headers,Location:'/'}});
  }
  if(path==='/media'&&r.method==='POST'){
    const size=Number(r.headers.get('content-length'));if(!Number.isFinite(size)||size<10000||size>MAX_MEDIA)throw new SafeError('Choose an MP4 between 10 KB and 90 MB',413);
    if(r.headers.get('content-type')!=='video/mp4')throw new SafeError('MP4 required');
    const reader=r.body.getReader();const first=await reader.read();if(first.done||first.value.length<12||new TextDecoder().decode(first.value.slice(4,8))!=='ftyp')throw new SafeError('Invalid MP4 file');
    let count=first.value.length;const stream=new ReadableStream({start(c){c.enqueue(first.value);},async pull(c){const next=await reader.read();if(next.done){if(count!==size){c.error(new Error('Length mismatch'));return;}c.close();return;}count+=next.value.length;if(count>size||count>MAX_MEDIA){await reader.cancel();c.error(new Error('Too large'));return;}c.enqueue(next.value);},cancel(){return reader.cancel();}});
    const id=crypto.randomUUID();const fixed=new FixedLengthStream(size);await Promise.all([stream.pipeTo(fixed.writable),env.MEDIA.put(id,fixed.readable,{httpMetadata:{contentType:'video/mp4'}})]);return json({media_key:id});
  }
  if(path==='/jobs'&&r.method==='POST'){
    const input=await boundedJSON(r),j=validateJob(input);if(!await readVault(env,'youtube'))throw new SafeError('Connect YouTube first',409);
    const kind=j.kind==='test'?'test':'post';if(kind==='test'&&(j.privacy!=='unlisted'||j.paid_promotion))throw new SafeError('Connection test must be unlisted without paid promotion');
    const media=await env.MEDIA.head(j.media_key);if(!media)throw new SafeError('Upload a video first');
    const due=j.due?Date.parse(j.due):Date.now();if(!Number.isFinite(due))throw new SafeError('Invalid publication time');
    try{await env.DB.prepare("INSERT INTO jobs(id,metadata,media_key,kind,status,due,created,updated) VALUES(?,?,?,?,'QUEUED',?,?,?)").bind(j.id,JSON.stringify(j),j.media_key,kind,due,Date.now(),Date.now()).run();}catch{throw new SafeError('Post ID or media already queued; use the status list to check it',409);}return json({queued:true,id:j.id});
  }
  throw new SafeError('Not found',404);
}
export default {async fetch(r,env){try{return await handle(r,env);}catch(e){if(!(e instanceof SafeError))console.error(JSON.stringify({event:'request_failed',path:new URL(r.url).pathname}));return json({error:e instanceof SafeError?e.message:'Request failed; please retry'},e instanceof SafeError?e.status:500);}},async scheduled(event,env,ctx){ctx.waitUntil(aipTick(env).catch(()=>console.error('apple_queue_check_failed')));ctx.waitUntil(usecTick(env).catch(()=>console.error('usec_public_queue_failed')));ctx.waitUntil(mbzTick(env).catch(()=>console.error('mbz_public_queue_failed')));ctx.waitUntil(eulTick(env).catch(()=>console.error('eul_private_queue_failed')));ctx.waitUntil(eulpTick(env).catch(()=>console.error('eul_public_queue_failed')));ctx.waitUntil(aokTick(env).catch(()=>console.error('academy_queue_check_failed')));ctx.waitUntil(waaTick(env).catch(()=>console.error('animals_queue_check_failed')));ctx.waitUntil(qcyTick(env).catch(()=>console.error('quantum_queue_check_failed')));ctx.waitUntil(covFirstTick(env).catch(()=>console.error('covalenta_first_release_error')));ctx.waitUntil(tteTick(env).catch(()=>console.error('tte_queue_check_failed')));ctx.waitUntil(rtlTick(env).catch(()=>console.error('rtl_queue_check_failed')));ctx.waitUntil(tick(env).catch(()=>console.error(JSON.stringify({event:'scheduler_failed'}))));}};
function page(){return new Response(`<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Acne Medicine · Publishing</title><style>body{font:16px system-ui;background:#f3f6f6;color:#143b3c;margin:0}main{max-width:900px;margin:auto;padding:40px 24px}h1{font-size:38px;letter-spacing:-1px}section{background:white;border:1px solid #d8e4e2;border-radius:18px;padding:24px;margin:20px 0}button{background:#14685f;color:white;border:0;padding:13px 19px;border-radius:8px;cursor:pointer}input,textarea,select{display:block;box-sizing:border-box;width:100%;margin:8px 0 18px;padding:10px;border:1px solid #abc3bf;border-radius:7px;font:inherit}input[type=checkbox]{display:inline;width:auto}code{overflow-wrap:anywhere}small{color:#536b68}#notice{white-space:pre-wrap}li{padding:8px 0}a{color:#14685f}</style><main><small>ROYAL RS · CHANNEL PUBLISHING</small><h1>Acne Medicine Johannesburg</h1><p>Connect once. Queue approved videos. Track verified uploads.</p><p id="notice" role="status">Opening your secure workspace…</p><div id="workspace" hidden><section><h2>1. Connect Google</h2><p id="connection"></p><div id="setup"><p>Create a <strong>Web application</strong> client in <a href="https://console.cloud.google.com/auth/clients?project=globalnewsflix-video" target="_blank" rel="noreferrer">GlobalNewsFlix Video</a>. Add this exact authorised redirect URI:</p><code id="callback"></code><p>Download the new client JSON and select it below. The existing Desktop JSON cannot be used here.</p><label>Web client JSON<input id="config" type="file" accept="application/json,.json"></label><button id="save">Save connection settings</button></div><p><button id="connect">Connect YouTube</button></p><small>Choose ecstacyspiritlifestyle@gmail.com and Acne Medicine Johannesburg. Only the expected channel is accepted.</small></section><section><h2>2. Queue a video</h2><button id="draft">Load prepared first post</button><p>First queue an unlisted connection test. Public posts wait until a test is verified.</p><label>Post ID<input id="postid" placeholder="amj001"></label><label>MP4 file (up to 90 MB)<input id="video" type="file" accept="video/mp4"></label><label>Title<input id="title" maxlength="100"></label><label>Description<textarea id="description" rows="5">We earn a commission if you buy through our link.</textarea></label><label>Post type<select id="kind"><option value="post">Product post</option><option value="test">Connection test</option></select></label><label>Visibility<select id="privacy"><option value="public">Public</option><option value="unlisted">Unlisted</option><option value="private">Private</option></select></label><label><input id="paid" type="checkbox" checked> Paid promotion / commission</label><p><label><input id="synthetic" type="checkbox"> Realistic altered or synthetic content requiring disclosure</label></p><label>Publish after (your local time; blank means next queue run)<input id="due" type="datetime-local"></label><button id="queue">Upload and queue</button></section><section><h2>Publishing status</h2><button id="refresh">Refresh</button><ul id="jobs"></ul><small>The queue runs every five minutes. Interrupted uploads stop for review to prevent duplicates. Uploaded media stays private in Cloudflare.</small></section></div></main><script src="/app.js"></script></html>`,{headers:{...headers,'Content-Type':'text/html;charset=utf-8','Content-Security-Policy':"default-src 'none'; script-src 'self'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"}});}
const APP = `const $=id=>document.getElementById(id);const note=s=>$('notice').textContent=s;async function api(path,body){const r=await fetch(path,body===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});const d=await r.json();if(!r.ok)throw Error(d.error);return d;}async function refresh(){const s=await api('/status');$('workspace').hidden=false;$('callback').textContent=s.callback;$('connection').textContent=s.connected?'Connected: '+s.channelTitle:s.configured?'Settings saved. Google approval is still required.':'Google Web client setup is required.';$('setup').hidden=s.connected;$('connect').disabled=!s.configured;$('jobs').replaceChildren();for(const j of s.jobs){const li=document.createElement('li');li.textContent=j.id+' — '+j.status+(j.note?' · '+j.note:'');if(j.video_id){const a=document.createElement('a');a.href='https://www.youtube.com/watch?v='+j.video_id;a.textContent=' View video';a.target='_blank';a.rel='noreferrer';li.append(a);}$('jobs').append(li);}}function act(id,fn){$(id).onclick=async()=>{const b=$(id);b.disabled=true;try{await fn();}catch(e){note(e.message);}finally{b.disabled=false;}};}act('draft',async()=>{const j=await api('/draft');$('postid').value=j.id;$('title').value=j.title;$('description').value=j.description;$('privacy').value=j.privacy;$('paid').checked=j.paid_promotion;$('synthetic').checked=j.contains_synthetic_media;note('First-post details loaded. Select the disclosed amj001.mp4 prepared by Claude.');});act('save',async()=>{const f=$('config').files[0];if(!f)throw Error('Select a Web client JSON');await api('/config',JSON.parse(await f.text()));$('config').value='';note('Connection settings saved securely.');await refresh();});act('connect',async()=>{const d=await api('/oauth/start',{});location.assign(d.url);});act('refresh',refresh);act('queue',async()=>{const f=$('video').files[0];if(!f)throw Error('Choose the MP4');if(f.size>94371840)throw Error('Maximum size is 90 MB');note('Uploading video to private storage…');const r=await fetch('/media',{method:'POST',headers:{'Content-Type':'video/mp4'},body:f});const m=await r.json();if(!r.ok)throw Error(m.error);await api('/jobs',{id:$('postid').value.trim(),title:$('title').value,description:$('description').value,media_key:m.media_key,kind:$('kind').value,privacy:$('privacy').value,paid_promotion:$('paid').checked,contains_synthetic_media:$('synthetic').checked,due:$('due').value?new Date($('due').value).toISOString():null});note('Queued. Publishing starts after channel and connection-test checks pass.');await refresh();});(async()=>{try{const fragment=location.hash;history.replaceState(null,'',location.pathname);if(fragment.startsWith('#key='))await api('/session',{key:decodeURIComponent(fragment.slice(5))});await refresh();note('Private publishing workspace.');}catch(e){note(e.message);}})();`;
const launchHandles = {
  'skincare.joburg':'SkincareJoburgRosebank',
  'skincare.durban':'SkincareDurbanWestville',
  'dermatologist.joburg':'DermatologistJoburgMidrand',
  'dermatology.joburg':'DermatologyJoburgBedfordview',
  'dermatology.durban':'DermatologyDurbanUmhlanga',
  'dermatology.capetown':'DermatologyCapeTown'
};
async function launchPage(env) {
  const rows = (await env.DB.prepare('SELECT domain,due,status FROM skincare_launch ORDER BY due').all()).results;
  const entries = rows.filter(x=>Object.hasOwn(launchHandles,x.domain)).map(x=>{
    const time = new Date(x.due).toLocaleString('en-ZA',{timeZone:'Africa/Johannesburg'});
    const action = x.status==='READY' ? '<form method="post" action="/launch/start/'+x.domain+'"><button>Connect @'+launchHandles[x.domain]+' and schedule</button></form>' : '';
    return '<section><h2>'+x.domain+'</h2><p>'+time+' SAST · '+x.status+'</p>'+action+'</section>';
  });
  entries.push(...await launch2Entries(env));
  return new Response('<!doctype html><meta name="viewport" content="width=device-width"><title>Skincare launch schedule</title><style>body{font:16px system-ui;max-width:48rem;margin:3rem auto;padding:1rem;color:#183631}section{border-top:1px solid #ccc;padding:1rem 0}button{padding:.8rem;background:#164e44;color:white;border:0;border-radius:.4rem}</style><h1>Skincare launch schedule</h1><p>Choose the matching YouTube channel at Google to schedule its launch video.</p>'+entries.join(''),{headers:{...headers,'Referrer-Policy':'same-origin','Content-Type':'text/html; charset=utf-8','Content-Security-Policy':"default-src 'none'; style-src 'unsafe-inline'; form-action 'self' https://accounts.google.com; frame-ancestors 'none'"}});
}
async function launchStart(env,origin,owner,domain) {
  if (!Object.hasOwn(launchHandles,domain)) throw new SafeError('Unknown channel');
  const row = await env.DB.prepare('SELECT status FROM skincare_launch WHERE domain=?').bind(domain).first();
  if(row?.status!=='READY') throw new SafeError('This launch has already started');
  const c=await readVault(env,'config'), state='launch.'+domain+'.'+random(), verifier=random();
  await env.DB.prepare('INSERT INTO oauth_states(state,owner,verifier,client,expires) VALUES(?,?,?,?,?)').bind(await hash(state),await hash(owner.id),await seal(env,verifier),c.client_id,Date.now()+600000).run();
  const p=new URLSearchParams({client_id:c.client_id,redirect_uri:origin+'/oauth/callback',response_type:'code',scope:SCOPES.join(' '),state,code_challenge:await hash(verifier),code_challenge_method:'S256',access_type:'online',prompt:'select_account consent'});
  return new Response(null,{status:303,headers:{...headers,Location:'https://accounts.google.com/o/oauth2/v2/auth?'+p}});
}
async function scheduleLaunch(env,state,token) {
  const domain=state.slice(7,state.lastIndexOf('.'));
  if(!Object.hasOwn(launchHandles,domain)||!SCOPES.every(s=>(token.scope||'').split(' ').includes(s)))throw new SafeError('Select the requested permissions and try again.');
  const auth={Authorization:'Bearer '+token.access_token};
  const channels=await google('https://www.googleapis.com/youtube/v3/channels?part=id,snippet&mine=true',{headers:auth});
  const ch=channels.items?.[0];
  if(channels.items?.length!==1||ch?.snippet?.customUrl?.toLowerCase()!=='@'+launchHandles[domain].toLowerCase())throw new SafeError('Select @'+launchHandles[domain]+' for this launch.');
  const row=await env.DB.prepare('SELECT * FROM skincare_launch WHERE domain=?').bind(domain).first();
  if(!row||row.status!=='READY')throw new SafeError('Already handled; check the launch schedule.');
  if(row.due<Date.now()+300000)throw new SafeError('This slot has passed; select a new future time.');
  const obj=await env.MEDIA.get(row.media_key);
  if(!obj)throw new SafeError('Staged media missing');
  const item=JSON.parse(row.metadata),publishAt=new Date(row.due).toISOString();
  const resource={snippet:{title:item.title,description:item.description,categoryId:'26',defaultLanguage:'en'},status:{privacyStatus:'private',publishAt,selfDeclaredMadeForKids:false},paidProductPlacementDetails:{hasPaidProductPlacement:true}};
  const claim=await env.DB.prepare("UPDATE skincare_launch SET status='UPLOADING' WHERE domain=? AND status='READY'").bind(domain).run();
  if(!claim.meta.changes)throw new SafeError('Already started');
  try {
    const start=await fetch('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status,paidProductPlacementDetails',{method:'POST',headers:{...auth,'Content-Type':'application/json','X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':String(obj.size)},body:JSON.stringify(resource),redirect:'manual'});
    if(!start.ok)throw new SafeError('YouTube upload setup failed (HTTP '+start.status+')');
    const dest=new URL(start.headers.get('location'));if(dest.origin!=='https://www.googleapis.com')throw new SafeError('Unexpected upload destination');
    const v=await google(dest.href,{method:'PUT',headers:{'Content-Type':'video/mp4','Content-Length':String(obj.size)},body:obj.body});
    if(!/^[\w-]{11}$/.test(v.id))throw new SafeError('Missing video ID');
    await env.DB.prepare('UPDATE skincare_launch SET video_id=? WHERE domain=?').bind(v.id,domain).run();
    const data=await google('https://www.googleapis.com/youtube/v3/videos?part=snippet,status,paidProductPlacementDetails&id='+v.id,{headers:auth});
    const itemRead=data.items?.[0];
    if(itemRead?.snippet.channelId!==ch.id||Date.parse(itemRead?.status.publishAt)!==row.due||itemRead?.status.privacyStatus!=='private'||itemRead?.paidProductPlacementDetails?.hasPaidProductPlacement!==true)throw new SafeError('Review scheduling details in YouTube Studio.');
    await env.DB.prepare("UPDATE skincare_launch SET status='SCHEDULED' WHERE domain=?").bind(domain).run();
  } catch(e) {await env.DB.prepare("UPDATE skincare_launch SET status='REVIEW' WHERE domain=?").bind(domain).run();throw e;}
  return new Response(null,{status:303,headers:{...headers,Location:'/launch'}});
}

// ---- Launch v2 (7 Nov 2026): one regular video + one Short per skincare channel, staged on the media branch under
// skincare-launch/v2/. Rows live in skincare_launch_v2 (one per video). One Google consent per channel schedules both
// of its rows: the worker fetches each MP4 and thumbnail from GitHub, checks the SHA-256 from the row, uploads it
// private with publishAt = due, sets the thumbnail, then reads the video back. Nothing is retried automatically.
const RAW = 'https://raw.githubusercontent.com/ramatladi/videosyndication/media/';
const hexOf = buf => [...new Uint8Array(buf)].map(b=>b.toString(16).padStart(2,'0')).join('');
async function rawGet(path, sha, max) {
  if (!/^skincare-launch\/v2\/[a-z.]+\/[a-z0-9-]+\.(mp4|jpg)$/.test(path)) throw new SafeError('Unexpected media path');
  const r = await fetch(RAW + path, {redirect:'manual', signal:AbortSignal.timeout(60000)});
  if (!r.ok) throw new SafeError('Staged file missing (HTTP '+r.status+')');
  const buf = await r.arrayBuffer();
  if (buf.byteLength < 1000 || buf.byteLength > max) throw new SafeError('Staged file size out of range');
  if (hexOf(await crypto.subtle.digest('SHA-256', buf)) !== sha) throw new SafeError('Staged file failed its SHA-256 check');
  return buf;
}
async function launch2Entries(env) {
  let rows;
  try { rows = (await env.DB.prepare('SELECT domain,format,due,status,video_id FROM skincare_launch_v2 ORDER BY domain,due').all()).results; }
  catch { return []; }
  const by = {};
  for (const x of rows) if (Object.hasOwn(launchHandles,x.domain)) (by[x.domain] ||= []).push(x);
  return Object.entries(by).map(([domain,list]) => {
    const lines = list.map(x => x.format+' · '+(x.due===0?'Immediate release':new Date(x.due).toLocaleString('en-ZA',{timeZone:'Africa/Johannesburg'})+' SAST')+' · '+x.status).join('<br>');
    const ready = list.some(x => x.status==='READY');
    const action = ready ? '<form method="post" action="/launch/v2/start/'+domain+'"><button>Connect @'+launchHandles[domain]+(list.every(x=>x.due===0)?' and publish now':' and schedule its video + Short')+'</button></form>' : '';
    return '<section><h2>'+domain+' · launch v2</h2><p>'+lines+'</p>'+action+'</section>';
  });
}
async function launch2Start(env,origin,owner,domain) {
  if (!Object.hasOwn(launchHandles,domain)) throw new SafeError('Unknown channel');
  const row = await env.DB.prepare("SELECT 1 FROM skincare_launch_v2 WHERE domain=? AND status='READY' LIMIT 1").bind(domain).first();
  if (!row) throw new SafeError('Nothing ready for this channel');
  const c=await readVault(env,'config'), state='launch2.'+domain+'.'+random(), verifier=random();
  await env.DB.prepare('INSERT INTO oauth_states(state,owner,verifier,client,expires) VALUES(?,?,?,?,?)').bind(await hash(state),await hash(owner.id),await seal(env,verifier),c.client_id,Date.now()+600000).run();
  const p=new URLSearchParams({client_id:c.client_id,redirect_uri:origin+'/oauth/callback',response_type:'code',scope:SCOPES.join(' '),state,code_challenge:await hash(verifier),code_challenge_method:'S256',access_type:'online',prompt:'select_account consent'});
  return new Response(null,{status:303,headers:{...headers,Location:'https://accounts.google.com/o/oauth2/v2/auth?'+p}});
}
export function launch2Resource(item, due) {
  if (typeof item.title!=='string'||!item.title.trim()||item.title.length>100||/[<>]/.test(item.title)) throw new SafeError('Bad title');
  if (typeof item.description!=='string'||!/earn a commission/i.test(item.description)||new TextEncoder().encode(item.description).length>5000) throw new SafeError('Bad description');
  const tags = Array.isArray(item.tags) ? item.tags.filter(t=>typeof t==='string') : [];
  if (tags.join(',').length > 500) throw new SafeError('Too many tags');
  return {snippet:{title:item.title,description:item.description,tags,categoryId:'26',defaultLanguage:'en',defaultAudioLanguage:'en'},
          status:{...(due===0?{privacyStatus:'public'}:{privacyStatus:'private',publishAt:new Date(due).toISOString()}),selfDeclaredMadeForKids:false,containsSyntheticMedia:false},
          paidProductPlacementDetails:{hasPaidProductPlacement:true}};
}
async function scheduleLaunch2(env,state,token) {
  const domain=state.slice(8,state.lastIndexOf('.'));
  if(!Object.hasOwn(launchHandles,domain)||!SCOPES.every(s=>(token.scope||'').split(' ').includes(s)))throw new SafeError('Select the requested permissions and try again.');
  const auth={Authorization:'Bearer '+token.access_token};
  const channels=await google('https://www.googleapis.com/youtube/v3/channels?part=id,snippet&mine=true',{headers:auth});
  const ch=channels.items?.[0];
  if(channels.items?.length!==1||ch?.snippet?.customUrl?.toLowerCase()!=='@'+launchHandles[domain].toLowerCase())throw new SafeError('Select @'+launchHandles[domain]+' for this launch.');
  const rows=(await env.DB.prepare("SELECT * FROM skincare_launch_v2 WHERE domain=? AND status='READY' ORDER BY due").bind(domain).all()).results;
  for (const row of rows) {
    if(row.due!==0 && row.due<Date.now()+600000){await env.DB.prepare("UPDATE skincare_launch_v2 SET status='REVIEW',note='Slot passed; set a new future due time' WHERE id=?").bind(row.id).run();continue;}
    const claim=await env.DB.prepare("UPDATE skincare_launch_v2 SET status='UPLOADING' WHERE id=? AND status='READY'").bind(row.id).run();
    if(!claim.meta.changes)continue;
    try {
      const item=JSON.parse(row.metadata), resource=launch2Resource(item,row.due);
      const video=await rawGet(row.media_path,row.sha256,MAX_MEDIA);
      const jpg=await rawGet(row.thumbnail_path,row.thumbnail_sha256,2*1024*1024);
      const start=await fetch('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status,paidProductPlacementDetails',{method:'POST',headers:{...auth,'Content-Type':'application/json','X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':String(video.byteLength)},body:JSON.stringify(resource),redirect:'manual',signal:AbortSignal.timeout(30000)});
      if(!start.ok)throw new SafeError('YouTube upload setup failed (HTTP '+start.status+')');
      const dest=new URL(start.headers.get('location')||'https://invalid');if(dest.origin!=='https://www.googleapis.com')throw new SafeError('Unexpected upload destination');
      const v=await google(dest.href,{method:'PUT',headers:{'Content-Type':'video/mp4','Content-Length':String(video.byteLength)},body:video});
      if(!/^[\w-]{11}$/.test(v.id))throw new SafeError('Missing video ID');
      await env.DB.prepare('UPDATE skincare_launch_v2 SET video_id=? WHERE id=?').bind(v.id,row.id).run();
      let note=null;
      try{
        await google('https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId='+v.id,{method:'POST',headers:{...auth,'Content-Type':'image/jpeg','Content-Length':String(jpg.byteLength)},body:jpg});}
      catch{note='Thumbnail not set; upload it in YouTube Studio';}
      const data=await google('https://www.googleapis.com/youtube/v3/videos?part=snippet,status,paidProductPlacementDetails&id='+v.id,{headers:auth});
      const got=data.items?.[0];
      if(got?.snippet.channelId!==ch.id||(row.due===0 ? got?.status.privacyStatus!=='public' : (Date.parse(got?.status.publishAt)!==row.due||got?.status.privacyStatus!=='private'))||got?.paidProductPlacementDetails?.hasPaidProductPlacement!==true)throw new SafeError('Review scheduling details in YouTube Studio.');
      await env.DB.prepare("UPDATE skincare_launch_v2 SET status=?,note=? WHERE id=?").bind(row.due===0?'PUBLISHED':'SCHEDULED',note,row.id).run();
    } catch(e) {
      await env.DB.prepare("UPDATE skincare_launch_v2 SET status='REVIEW',note=? WHERE id=?").bind(e instanceof SafeError?e.message:'Upload interrupted; check YouTube Studio before retrying',row.id).run();
    }
  }
  return new Response(null,{status:303,headers:{...headers,Location:'/launch'}});
}

/* Real Trillionaire Luxury uses the registered web client, never a different channel's grant. */
const RTL='UCtGNlPxqPtkqjW24AUkkxWQ', RTL_HANDLE='@RealTrillionaireLuxuryTV', RTL_ORIGIN='https://acne-youtube-automation.ramatladi-mphela.workers.dev';
const rtlDay=(now=Date.now())=>new Date(now+7200000).toISOString().slice(0,10);
const rtlQuery=(env,sql,...args)=>env.DB.prepare(sql).bind(...args);
async function rtlIdentity(access_token){
  const auth={Authorization:'Bearer '+access_token};
  const d=await google('https://www.googleapis.com/youtube/v3/channels?part=id,snippet,contentDetails&mine=true',{headers:auth});
  const ch=d.items?.[0];
  const count=d.items?.length||0;
  if(!count)throw new SafeError('Google returned no owned YouTube channel. Check the owner account in YouTube Studio. No connection saved.',403);
  if(count!==1||d.nextPageToken)throw new SafeError('Google returned multiple channels. Select only '+RTL_HANDLE+'. No connection saved.',403);
  if(!ch.id||ch.id!==RTL){
    const label=String(ch.snippet?.customUrl||ch.snippet?.title||'unnamed channel').slice(0,100);
    throw new SafeError('Google returned '+label+' ('+ch.id+'). Expected '+RTL_HANDLE+' ('+RTL+'). No connection saved.',403);
  }
  // A missing or legacy custom URL cannot establish handle ownership. Cross-check it by ID.
  if(ch.snippet?.customUrl?.toLowerCase()!==RTL_HANDLE.toLowerCase()){
    const byHandle=await google('https://www.googleapis.com/youtube/v3/channels?part=id&forHandle='+encodeURIComponent(RTL_HANDLE),{headers:auth});
    if(byHandle.items?.length!==1||byHandle.items[0].id!==RTL)
      throw new SafeError('The channel ID matched, but YouTube could not confirm '+RTL_HANDLE+'. No connection saved.',403);
  }
  if(!ch.contentDetails?.relatedPlaylists?.uploads)throw new SafeError('Channel matched but the uploads playlist is unavailable. No connection saved.',403);
  return {auth,uploads:ch.contentDetails.relatedPlaylists.uploads};
}
function rtlPage(message,button=false){
  return new Response('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Real Trillionaire Luxury | YouTube</title><style>body{background:#10151b;color:#faf6ef;font:17px/1.6 system-ui;max-width:36em;margin:10vh auto;padding:24px}h1{font:42px Georgia}small,a{color:#e3c596}button{background:#e3c596;color:#161b20;padding:16px 24px;border:0;border-radius:6px;font:bold 16px system-ui;cursor:pointer}</style><small>YOUTUBE &nbsp; / &nbsp; CHANNEL PUBLISHING</small><h1>Real Trillionaire Luxury</h1><p>'+message+'</p>'+(button?'<form method="get" action="/rtl/connect"><button>Continue with Google</button></form>':'')+'<p><a href="https://www.youtube.com/@RealTrillionaireLuxuryTV">View channel</a></p></html>',{headers:{...headers,'Content-Type':'text/html;charset=utf-8','X-Robots-Tag':'noindex','Content-Security-Policy':"default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'"}});
}
async function rtlConnect(r,env,u){
  // Start on the registered callback host, so its host-only PKCE cookie returns.
  if(u.origin==='https://publish.acnemedicine.co.za' && (u.pathname==='/rtl'||u.pathname==='/rtl/connect'))
    return new Response(null,{status:303,headers:{...headers,Location:RTL_ORIGIN+u.pathname}});
  if(u.origin!==RTL_ORIGIN)throw new SafeError('Wrong host',403);
  const c=await readVault(env,'config');
  if(!c?.client_id||!c.client_secret)throw new SafeError('Web client unavailable',503);
  const connected=await readVault(env,'rtl_youtube');
  if(u.pathname==='/rtl'&&r.method==='GET'){
    if(connected)return rtlPage('Channel connected. The cloud publisher checks the queue every five minutes.');
    return rtlPage('Select <strong>@RealTrillionaireLuxuryTV</strong> in Google. Allow YouTube read and upload access for scheduled publishing. The first public releases are <em>The Light in the Room</em> and <em>Red in Motion</em>. Only this channel can be connected.',true);
  }
  // Only start a PKCE challenge on navigation. The verified callback alone stores a grant.
  if(u.pathname==='/rtl/connect'&&r.method==='POST'&&r.headers.get('origin')!==RTL_ORIGIN)
    return new Response(null,{status:303,headers:{...headers,Location:'/rtl'}});
  if(u.pathname==='/rtl/connect'&&(r.method==='GET'||r.method==='POST')){
    if(connected)return new Response(null,{status:303,headers:{...headers,Location:'/rtl'}});
    const state='rtl.'+random(),verifier=random();
    const params=new URLSearchParams({client_id:c.client_id,redirect_uri:RTL_ORIGIN+'/oauth/callback',response_type:'code',scope:SCOPES.join(' '),state,code_challenge:await hash(verifier),code_challenge_method:'S256',access_type:'offline',prompt:'select_account consent'});
    const value=await seal(env,{state,verifier,expires:Date.now()+900000});
    return new Response(null,{status:303,headers:{...headers,'Set-Cookie':cookie('__Host-rtl',value,900),Location:'https://accounts.google.com/o/oauth2/v2/auth?'+params}});
  }
  if(u.pathname!=='/oauth/callback'||r.method!=='GET')throw new SafeError('Invalid request',400);
  const enc=getCookie(r,'__Host-rtl');
  if(!enc)throw new SafeError('Start again at /rtl in the same browser.');
  const grant=await unseal(env,enc);
  if(grant.expires<Date.now()||!grant.verifier||grant.state!==u.searchParams.get('state')||!u.searchParams.get('code'))throw new SafeError('Consent expired or cancelled. Restart at /rtl.');
  const t=await google('https://oauth2.googleapis.com/token',{method:'POST',body:new URLSearchParams({...c,grant_type:'authorization_code',code:u.searchParams.get('code'),code_verifier:grant.verifier,redirect_uri:RTL_ORIGIN+'/oauth/callback'})});
  if(!t.refresh_token||!t.access_token||!SCOPES.every(s=>t.scope?.split(' ').includes(s)))throw new SafeError('Offline YouTube read and upload permissions required. Restart at /rtl.');
  await rtlIdentity(t.access_token);
  await writeVault(env,'rtl_youtube',{channel:RTL,refresh_token:t.refresh_token});
  return new Response(null,{status:303,headers:{...headers,Location:'/rtl','Set-Cookie':cookie('__Host-rtl','',0)}});
}
export async function rtlTick(env){
  const q=(sql,...args)=>rtlQuery(env,sql,...args);
  const today=rtlDay();
  const job=await q("SELECT * FROM rtl_jobs WHERE status IN ('queued','checking') AND due<=? AND (status='checking' OR NOT EXISTS (SELECT 1 FROM rtl_jobs x WHERE x.kind=rtl_jobs.kind AND x.day=?)) ORDER BY status,due,id LIMIT 1",Date.now(),today).first();
  if(!job)return;
  const grant=await readVault(env,'rtl_youtube');
  if(grant?.channel!==RTL)return;
  const c=await readVault(env,'config');
  const t=await google('https://oauth2.googleapis.com/token',{method:'POST',body:new URLSearchParams({...c,grant_type:'refresh_token',refresh_token:grant.refresh_token})});
  const {auth,uploads}=await rtlIdentity(t.access_token);
  if(job.status==='checking'){
    const info=await google('https://www.googleapis.com/youtube/v3/videos?part=snippet,status&id='+encodeURIComponent(job.video_id),{headers:auth});
    const v=info.items?.[0];
    if(!v||v.status.uploadStatus==='uploaded')return;
    const ok=v.snippet.channelId===RTL&&v.status.privacyStatus==='public'&&v.status.uploadStatus==='processed';
    await q("UPDATE rtl_jobs SET status=? WHERE id=?",ok?'public':'review',job.id).run();return;
  }
  const list=await google('https://www.googleapis.com/youtube/v3/playlistItems?part=snippet,contentDetails&maxResults=50&playlistId='+encodeURIComponent(uploads),{headers:auth});
  if(!Array.isArray(list.items))throw Error('Inventory unavailable');
  const norm=x=>x.toLowerCase().replace(/[^a-z0-9]/g,'');
  const existing=list.items.find(v=>norm(v.snippet.title).startsWith(norm(job.title.split(' | ')[0])));
  if(existing){
    await q("UPDATE rtl_jobs SET status='review',video_id=? WHERE id=? AND status='queued'",existing.contentDetails.videoId,job.id).run();return;
  }
  const ours=(await q("SELECT video_id FROM rtl_jobs WHERE day=? AND video_id IS NOT NULL",today).all()).results;
  if(list.items.some(v=>rtlDay(Date.parse(v.snippet.publishedAt))===today&&!ours.some(row=>row.video_id===v.contentDetails.videoId)))return;
  const bytes=new Uint8Array(job.size);
  let pos=0;
  for(let i=0;i<job.parts;i++){
    const obj=await env.MEDIA.get(job.prefix+String(i).padStart(2,'0'));
    if(!obj)throw Error('Missing video part');
    const data=new Uint8Array(await obj.arrayBuffer());bytes.set(data,pos);pos+=data.length;
  }
  if(pos!==job.size||hexOf(await crypto.subtle.digest('SHA-256',bytes))!==job.sha)throw Error('Invalid media digest');
  if(rtlDay()!==today)return;
  const claimed=await q("UPDATE OR IGNORE rtl_jobs SET status='sending',day=? WHERE id=? AND status='queued'",today,job.id).run();
  if(claimed.meta.changes!==1)return;
  try{
    const resource={snippet:{title:job.title,description:job.description,categoryId:job.kind==='short'?'2':'22'},status:{privacyStatus:'public',selfDeclaredMadeForKids:false,containsSyntheticMedia:!!job.synthetic}};
    const init=await fetch('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',{method:'POST',headers:{...auth,'Content-Type':'application/json','X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':String(bytes.length)},body:JSON.stringify(resource),redirect:'manual'});
    const dest=new URL(init.headers.get('location')||'https://invalid');
    if(!init.ok||dest.origin!=='https://www.googleapis.com')throw Error('Upload initiation failed');
    const result=await google(dest.href,{method:'PUT',headers:{'Content-Type':'video/mp4'},body:bytes,signal:AbortSignal.timeout(180000)});
    if(!result.id||result.snippet?.channelId!==RTL)throw Error('Check upload');
    await q("UPDATE rtl_jobs SET status='checking',video_id=? WHERE id=?",result.id,job.id).run();
  }catch{
    await q("UPDATE rtl_jobs SET status='review' WHERE id=? AND status='sending'",job.id).run();
  }
}

/* TopTenEverything uses the registered web client, never a different channel's grant. */
const TTE='UCZO4ZHUbvhJqGhaTFsa4_CA', TTE_HANDLE='@TopTenEverythingDaily', TTE_ORIGIN='https://acne-youtube-automation.ramatladi-mphela.workers.dev';
const tteDay=(now=Date.now())=>new Date(now+7200000).toISOString().slice(0,10);
const tteQuery=(env,sql,...args)=>env.DB.prepare(sql).bind(...args);
async function tteIdentity(access_token){
  const auth={Authorization:'Bearer '+access_token};
  const d=await google('https://www.googleapis.com/youtube/v3/channels?part=id,snippet,contentDetails&mine=true',{headers:auth});
  const ch=d.items?.[0];
  const count=d.items?.length||0;
  if(!count)throw new SafeError('Google returned no owned YouTube channel. Check the owner account in YouTube Studio. No connection saved.',403);
  if(count!==1||d.nextPageToken)throw new SafeError('Google returned multiple channels. Select only '+TTE_HANDLE+'. No connection saved.',403);
  if(!ch.id||ch.id!==TTE){
    const label=String(ch.snippet?.customUrl||ch.snippet?.title||'unnamed channel').slice(0,100);
    throw new SafeError('Google returned '+label+' ('+ch.id+'). Expected '+TTE_HANDLE+' ('+TTE+'). No connection saved.',403);
  }
  // A missing or legacy custom URL cannot establish handle ownership. Cross-check it by ID.
  if(ch.snippet?.customUrl?.toLowerCase()!==TTE_HANDLE.toLowerCase()){
    const byHandle=await google('https://www.googleapis.com/youtube/v3/channels?part=id&forHandle='+encodeURIComponent(TTE_HANDLE),{headers:auth});
    if(byHandle.items?.length!==1||byHandle.items[0].id!==TTE)
      throw new SafeError('The channel ID matched, but YouTube could not confirm '+TTE_HANDLE+'. No connection saved.',403);
  }
  if(!ch.contentDetails?.relatedPlaylists?.uploads)throw new SafeError('Channel matched but the uploads playlist is unavailable. No connection saved.',403);
  return {auth,uploads:ch.contentDetails.relatedPlaylists.uploads};
}
function ttePage(message,button=false){
  return new Response('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>TopTenEverything | YouTube</title><style>body{background:#10151b;color:#faf6ef;font:17px/1.6 system-ui;max-width:36em;margin:10vh auto;padding:24px}h1{font:42px Georgia}small,a{color:#bcf764}button{background:#bcf764;color:#161b20;padding:16px 24px;border:0;border-radius:6px;font:bold 16px system-ui;cursor:pointer}</style><small>YOUTUBE &nbsp; / &nbsp; CHANNEL PUBLISHING</small><h1>TopTenEverything</h1><p>'+message+'</p>'+(button?'<form method="get" action="/tte/connect"><button>Continue with Google</button></form>':'')+'<p><a href="https://www.youtube.com/@TopTenEverythingDaily">View channel</a></p></html>',{headers:{...headers,'Content-Type':'text/html;charset=utf-8','X-Robots-Tag':'noindex','Content-Security-Policy':"default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'"}});
}
async function tteConnect(r,env,u){
  // Start on the registered callback host, so its host-only PKCE cookie returns.
  if(u.origin==='https://publish.acnemedicine.co.za' && (u.pathname==='/tte'||u.pathname==='/tte/connect'))
    return new Response(null,{status:303,headers:{...headers,Location:TTE_ORIGIN+u.pathname}});
  if(u.origin!==TTE_ORIGIN)throw new SafeError('Wrong host',403);
  const c=await readVault(env,'config');
  if(!c?.client_id||!c.client_secret)throw new SafeError('Web client unavailable',503);
  const connected=await readVault(env,'tte_youtube');
  if(u.pathname==='/tte'&&r.method==='GET'){
    if(connected)return ttePage('Channel connected. The cloud publisher checks the queue every five minutes.');
    return ttePage('Select <strong>@TopTenEverythingDaily</strong> in Google. Allow YouTube read and upload access for scheduled publishing. Only this channel can be connected.',true);
  }
  // Only start a PKCE challenge on navigation. The verified callback alone stores a grant.
  if(u.pathname==='/tte/connect'&&r.method==='POST'&&r.headers.get('origin')!==TTE_ORIGIN)
    return new Response(null,{status:303,headers:{...headers,Location:'/tte'}});
  if(u.pathname==='/tte/connect'&&(r.method==='GET'||r.method==='POST')){
    if(connected)return new Response(null,{status:303,headers:{...headers,Location:'/tte'}});
    const state='tte.'+random(),verifier=random();
    const params=new URLSearchParams({client_id:c.client_id,redirect_uri:TTE_ORIGIN+'/oauth/callback',response_type:'code',scope:SCOPES.join(' '),state,code_challenge:await hash(verifier),code_challenge_method:'S256',access_type:'offline',prompt:'select_account consent'});
    const value=await seal(env,{state,verifier,expires:Date.now()+900000});
    return new Response(null,{status:303,headers:{...headers,'Set-Cookie':cookie('__Host-tte',value,900),Location:'https://accounts.google.com/o/oauth2/v2/auth?'+params}});
  }
  if(u.pathname!=='/oauth/callback'||r.method!=='GET')throw new SafeError('Invalid request',400);
  const enc=getCookie(r,'__Host-tte');
  if(!enc)throw new SafeError('Start again at /tte in the same browser.');
  const grant=await unseal(env,enc);
  if(grant.expires<Date.now()||!grant.verifier||grant.state!==u.searchParams.get('state')||!u.searchParams.get('code'))throw new SafeError('Consent expired or cancelled. Restart at /tte.');
  const t=await google('https://oauth2.googleapis.com/token',{method:'POST',body:new URLSearchParams({...c,grant_type:'authorization_code',code:u.searchParams.get('code'),code_verifier:grant.verifier,redirect_uri:TTE_ORIGIN+'/oauth/callback'})});
  if(!t.refresh_token||!t.access_token||!SCOPES.every(s=>t.scope?.split(' ').includes(s)))throw new SafeError('Offline YouTube read and upload permissions required. Restart at /tte.');
  await tteIdentity(t.access_token);
  await writeVault(env,'tte_youtube',{channel:TTE,refresh_token:t.refresh_token});
  return new Response(null,{status:303,headers:{...headers,Location:'/tte','Set-Cookie':cookie('__Host-tte','',0)}});
}
export async function tteTick(env){
  const q=(sql,...args)=>tteQuery(env,sql,...args);
  const today=tteDay();
  const job=await q("SELECT * FROM tte_jobs WHERE status IN ('queued','checking') AND due<=? AND (status='checking' OR NOT EXISTS (SELECT 1 FROM tte_jobs x WHERE x.kind=tte_jobs.kind AND x.day=?)) ORDER BY status,due,id LIMIT 1",Date.now(),today).first();
  if(!job)return;
  const grant=await readVault(env,'tte_youtube');
  if(grant?.channel!==TTE)return;
  const c=await readVault(env,'config');
  const t=await google('https://oauth2.googleapis.com/token',{method:'POST',body:new URLSearchParams({...c,grant_type:'refresh_token',refresh_token:grant.refresh_token})});
  const {auth,uploads}=await tteIdentity(t.access_token);
  if(job.status==='checking'){
    const info=await google('https://www.googleapis.com/youtube/v3/videos?part=snippet,status&id='+encodeURIComponent(job.video_id),{headers:auth});
    const v=info.items?.[0];
    if(!v||v.status.uploadStatus==='uploaded')return;
    const ok=v.snippet.channelId===TTE&&v.status.privacyStatus==='public'&&v.status.uploadStatus==='processed';
    await q("UPDATE tte_jobs SET status=? WHERE id=?",ok?'public':'review',job.id).run();return;
  }
  const list=await google('https://www.googleapis.com/youtube/v3/playlistItems?part=snippet,contentDetails&maxResults=50&playlistId='+encodeURIComponent(uploads),{headers:auth});
  if(!Array.isArray(list.items))throw Error('Inventory unavailable');
  const norm=x=>x.toLowerCase().replace(/[^a-z0-9]/g,'');
  const existing=list.items.find(v=>norm(v.snippet.title).startsWith(norm(job.title.split(' | ')[0])));
  if(existing){
    await q("UPDATE tte_jobs SET status='review',video_id=? WHERE id=? AND status='queued'",existing.contentDetails.videoId,job.id).run();return;
  }
  const ours=(await q("SELECT video_id FROM tte_jobs WHERE day=? AND video_id IS NOT NULL",today).all()).results;
  if(list.items.some(v=>tteDay(Date.parse(v.snippet.publishedAt))===today&&!ours.some(row=>row.video_id===v.contentDetails.videoId)))return;
  const bytes=new Uint8Array(job.size);
  let pos=0;
  for(let i=0;i<job.parts;i++){
    const obj=await env.MEDIA.get(job.prefix+String(i).padStart(2,'0'));
    if(!obj)throw Error('Missing video part');
    const data=new Uint8Array(await obj.arrayBuffer());bytes.set(data,pos);pos+=data.length;
  }
  if(pos!==job.size||hexOf(await crypto.subtle.digest('SHA-256',bytes))!==job.sha)throw Error('Invalid media digest');
  if(tteDay()!==today)return;
  const claimed=await q("UPDATE OR IGNORE tte_jobs SET status='sending',day=? WHERE id=? AND status='queued'",today,job.id).run();
  if(claimed.meta.changes!==1)return;
  try{
    const resource={snippet:{title:job.title,description:job.description,categoryId:'27'},status:{privacyStatus:'public',selfDeclaredMadeForKids:false,containsSyntheticMedia:!!job.synthetic}};
    const init=await fetch('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',{method:'POST',headers:{...auth,'Content-Type':'application/json','X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':String(bytes.length)},body:JSON.stringify(resource),redirect:'manual'});
    const dest=new URL(init.headers.get('location')||'https://invalid');
    if(!init.ok||dest.origin!=='https://www.googleapis.com')throw Error('Upload initiation failed');
    const result=await google(dest.href,{method:'PUT',headers:{'Content-Type':'video/mp4'},body:bytes,signal:AbortSignal.timeout(180000)});
    if(!result.id||result.snippet?.channelId!==TTE)throw Error('Check upload');
    await q("UPDATE tte_jobs SET status='checking',video_id=? WHERE id=?",result.id,job.id).run();
  }catch{
    await q("UPDATE tte_jobs SET status='review' WHERE id=? AND status='sending'",job.id).run();
  }
}
// Covalenta is an isolated consumer of the already-registered Google Web client.
// No config, original grant, scheduler, media or other channel is changed.
const COV_ID = 'UCDzutTIwngH6L7mmPuYSjPA';
const COV_HANDLE = '@CovalentaGlobal';
const COV_ORIGIN = 'https://acne-youtube-automation.ramatladi-mphela.workers.dev';
const COV_GRANT = 'covalenta_youtube';
const COV_AUD = 'urn:royal-rs:youtube:covalenta';
const COV_ISS = 'https://token.actions.githubusercontent.com';
const COV_REPO = 'ramatladi/videosyndication';
const COV_WORKFLOWS = new Set([
  COV_REPO+'/.github/workflows/covalenta.yml@refs/heads/main',
  COV_REPO+'/.github/workflows/covalenta-first-release.yml@refs/heads/main'
]);
const covFail = () => new SafeError('Authorized Covalenta GitHub runner required',403);
function covDecode(part) {
  return JSON.parse(new TextDecoder().decode(un64(part)));
}
export async function covOidc(r, fetchKeys=fetch, now=Math.floor(Date.now()/1000)) {
  let check='request';
  try {
    if(r.method!=='POST'||r.headers.has('origin'))throw covFail();
    const m=(r.headers.get('authorization')||'').match(/^Bearer ([A-Za-z0-9_.-]{1,16000})$/);
    if(!m)throw covFail();
    const pieces=m[1].split('.');
    if(pieces.length!==3)throw covFail();
    const [head,payload,signature]=pieces;
    check='decode';const h=covDecode(head), p=covDecode(payload);
    check='header';if(h.alg!=='RS256'||typeof h.kid!=='string'||!h.kid||h.kid.length>256)throw covFail();
    check='clock';const clocks=[p.exp,p.iat,p.nbf];
    if(clocks.some(x=>!Number.isSafeInteger(x))||p.exp<=now||p.nbf>now+30||p.iat>now+30||p.exp-p.iat>600||p.iat<now-600||p.exp-p.iat<=0)throw covFail();
    const claims={
      issuer:p.iss===COV_ISS,audience:p.aud===COV_AUD,repository:p.repository===COV_REPO,
      repository_id:p.repository_id==='1411138832',owner_id:p.repository_owner_id==='60262099',
      subject:['repo:'+COV_REPO+':ref:refs/heads/main','repo:ramatladi@60262099/videosyndication@1411138832:ref:refs/heads/main'].includes(p.sub),
      ref:p.ref==='refs/heads/main',runner:p.runner_environment==='github-hosted',workflow:COV_WORKFLOWS.has(p.workflow_ref),
      event:['push','workflow_dispatch','schedule'].includes(p.event_name)
    };
    const mismatch=Object.keys(claims).filter(k=>!claims[k]);if(mismatch.length){check='claim-'+mismatch.join('-');throw covFail();}
    check='jwks-fetch';const res=await fetchKeys(COV_ISS+'/.well-known/jwks',{redirect:'manual',signal:AbortSignal.timeout(15000)});
    if(!res.ok)throw covFail();
    check='jwks-match';const keys=(await res.json()).keys;
    const match=Array.isArray(keys)?keys.filter(k=>k.kid===h.kid&&k.kty==='RSA'&&(!k.alg||k.alg==='RS256')&&(!k.use||k.use==='sig')):[];
    if(match.length!==1)throw covFail();
    check='key-import';const key=await crypto.subtle.importKey('jwk',match[0],{name:'RSASSA-PKCS1-v1_5',hash:'SHA-256'},false,['verify']);
    check='signature';if(!await crypto.subtle.verify('RSASSA-PKCS1-v1_5',key,un64(signature),encoder.encode(head+'.'+payload)))throw covFail();
  } catch { const e=covFail();e.authCheck=check;throw e; }
}
async function covIdentity(token){
  const d=await google('https://www.googleapis.com/youtube/v3/channels?part=id,snippet,contentDetails&mine=true',{headers:{Authorization:'Bearer '+token}});
  const ch=d.items?.[0];
  if(d.items?.length!==1||d.nextPageToken||ch?.id!==COV_ID||ch.snippet?.customUrl?.toLowerCase()!==COV_HANDLE.toLowerCase()||!ch.contentDetails?.relatedPlaylists?.uploads)
    throw new SafeError('Google did not authorize exactly @CovalentaGlobal. No grant saved.',403);
}
function covPage(connected){
  return new Response('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Covalenta | YouTube</title><style>body{font:17px system-ui;max-width:38rem;margin:12vh auto;padding:24px;color:#173b39}a{color:#14685f}button{background:#14685f;color:white;font:bold 16px system-ui;border:0;border-radius:8px;padding:16px 22px}</style><h1>Covalenta YouTube</h1><p>'+(connected?'Connected. Cloud publishing is enabled.':'Connect only @CovalentaGlobal to the existing Google publishing app. Select Covalenta when Google prompts for a channel.')+'</p>'+(connected?'':'<form action="/covalenta/connect" method="get"><button>Continue with Google</button></form>')+'<p><a href="https://www.youtube.com/@CovalentaGlobal">View channel</a></p></html>',{headers:{...headers,'Content-Type':'text/html;charset=utf-8','X-Robots-Tag':'noindex','Content-Security-Policy':"default-src 'none'; style-src 'unsafe-inline'; form-action 'self' https://accounts.google.com; base-uri 'none'; frame-ancestors 'none'"}});
}
export async function covConnect(r,env,u){
  if(u.origin!==COV_ORIGIN)throw new SafeError('Wrong host',403);
  if(u.pathname==='/covalenta/token'){
    try{await covOidc(r);}catch(e){return new Response(JSON.stringify({error:"Authorized Covalenta GitHub runner required"}),{status:403,headers:{...headers,"Content-Type":"application/json","X-Covalenta-Auth-Check":e.authCheck||"request"}});}
    const grant=await readVault(env,COV_GRANT);
    if(!grant||grant.channel!==COV_ID)throw new SafeError('Covalenta connection pending. Approve Google access first.',409);
    const c=await readVault(env,'config');
    if(!c?.client_id||!c.client_secret)throw new SafeError('Web client unavailable',503);
    const t=await google('https://oauth2.googleapis.com/token',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({...c,grant_type:'refresh_token',refresh_token:grant.refresh_token})});
    if(typeof t.access_token!=='string'||!SCOPES.every(s=>t.scope?.split(' ').includes(s)))throw new SafeError('Google grant is missing required scopes',403);
    await covIdentity(t.access_token);
    return json({channel_id:COV_ID,access_token:t.access_token,expires_in:t.expires_in},200);
  }
  if(r.method!=='GET')throw new SafeError('Method rejected',405);
  const connected=await readVault(env,COV_GRANT);
  if(u.pathname==='/covalenta')return covPage(connected?.channel===COV_ID);
  if(connected?.channel===COV_ID)return new Response(null,{status:303,headers:{...headers,Location:'/covalenta'}});
  const c=await readVault(env,'config');
  if(!c?.client_id||!c.client_secret)throw new SafeError('Web client unavailable',503);
  if(u.pathname==='/covalenta/connect'){
    const state='cov.'+random(),verifier=random();
    const value=await seal(env,{state,verifier,expires:Date.now()+600000});
    const p=new URLSearchParams({client_id:c.client_id,redirect_uri:COV_ORIGIN+'/oauth/callback',response_type:'code',scope:SCOPES.join(' '),state,code_challenge:await hash(verifier),code_challenge_method:'S256',access_type:'offline',prompt:'select_account consent'});
    return new Response(null,{status:303,headers:{...headers,'Set-Cookie':cookie('__Host-cov',value,600),Location:'https://accounts.google.com/o/oauth2/v2/auth?'+p}});
  }
  if(u.pathname!=='/oauth/callback')throw new SafeError('Invalid request',400);
  const enc=getCookie(r,'__Host-cov');
  if(!enc)throw new SafeError('Start again at /covalenta in the same browser.');
  const grant=await unseal(env,enc);
  const code=u.searchParams.get('code');
  if(grant.expires<Date.now()||grant.state!==u.searchParams.get('state')||!grant.verifier||!code)throw new SafeError('Consent expired or cancelled. Restart at /covalenta.');
  const t=await google('https://oauth2.googleapis.com/token',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({...c,grant_type:'authorization_code',code,code_verifier:grant.verifier,redirect_uri:COV_ORIGIN+'/oauth/callback'})});
  if(typeof t.refresh_token!=='string'||typeof t.access_token!=='string'||!SCOPES.every(s=>t.scope?.split(' ').includes(s)))throw new SafeError('Offline read and upload permissions required. Restart at /covalenta.');
  await covIdentity(t.access_token);
  // A subsequent grant can never replace an existing grant (or another channel).
  await env.DB.prepare('INSERT OR IGNORE INTO vault(name,value) VALUES(?,?)').bind(COV_GRANT,await seal(env,{channel:COV_ID,refresh_token:t.refresh_token})).run();
  return new Response(null,{status:303,headers:{...headers,Location:'/covalenta','Set-Cookie':cookie('__Host-cov','',0)}});
}

// Owner-approved, exact one-time Covalenta landscape. Never reads another channel's grant.
const COV_FIRST = {"handle":"@CovalentaGlobal","slot_sast":"2026-12-30 19:30","format":"video","slug":"cov-2026-12-30-video","title":"How to Price a Job: A Simple Guide for Contractors","description":"How to price a job as a contractor or service professional: count your real labor hours, add materials and waste, cover your overhead, allow for the unknown, add profit, and check the job afterwards.\n\nChapters\n0:00 Intro\n0:21 1. Labor\n0:49 2. Materials\n1:01 3. Overhead\n1:43 4. Profit\n2:01 5. The unknown\n2:16 6. Check the market\n2:28 7. Send it clearly\n2:40 8. Learn from every job\n2:53 Quick recap\n\nMore advice, and licensed professionals: https://covalenta.com\n\nFull narration\nYou worked hard all month, and there is still not much left in the bank. Often the problem is not the work. It is the price. Here is a simple way to build one.\n\nEvery price has the same building blocks. Your labor. Your materials. Your overhead, which is the cost of being in business. And your profit. Miss one, and you pay for it yourself.\n\nStart with labor, and count every hour, not only the hours on the tools. Add the drive there and back. Add the trip to the store. Add the setup, and the clean-up. Those hours are real, so they belong in the price.\n\nThen use what an hour really costs you. If you have a team, that is more than the wage. There are payroll taxes, workers' compensation, and paid time off. And if you work alone, pay yourself a wage too. Your time is not free.\n\nNext, materials. List everything, even the small things. Allow for waste, because tiles break, and boards get cut. Include delivery. And check today's prices, because last year's number can hurt you.\n\nNow overhead. These are the bills that arrive even when you have no work. Your phone. Your business insurance. Your vehicle. Your software and your advertising. No single customer sees them, but every job has to help pay for them.\n\nHere is one simple way to spread it out. Add up a normal month of overhead. Count the hours you can really bill in that month. Divide the first number by the second. That is what each hour of work has to carry.\n\nBe honest about those billable hours. Estimates, phone calls and paperwork all take time that nobody pays for. If you count a full week, when you can only bill part of it, every job will be priced too low.\n\nThen add profit. It is not your wage. It is what lets you replace a tool, survive a slow month, and grow. And watch the math. Say a job costs you one thousand dollars, and you add twenty percent. The price is twelve hundred. But two hundred out of twelve hundred is only about seventeen percent.\n\nWhat about the unknown? Old houses hide things. So write down what you assumed, and what happens if it is wrong. A good answer to a customer is, I'll stop, show you, and give you a price first. Be careful with, it should be fine.\n\nNow look at what others charge in your area, but do not simply copy them. You do not know their costs, or if they are making any money. If your price is higher, be ready to show what the customer gets for it.\n\nWhen you send the price, make it easy to say yes. Say exactly what is included. Say what is not. Give a date when the price expires. And say how, and when, you want to be paid.\n\nAnd here is the habit that makes you better at this. After each job, compare the hours you guessed with the hours you worked. In this example, the job ran over. Do it every time, and your next price will be closer to the truth.\n\nSo, count every hour. List every material. Spread out your overhead. Then add your profit, and write it all down clearly.\n\nFor more practical advice, subscribe, or visit covalenta.com.\n\nThis is general guidance, not professional advice. Rules and requirements vary by area.\n\nCovalenta: one request, one fixed price, one licensed professional. Subscribe: https://www.youtube.com/@CovalentaGlobal\n\n#HowToPriceAJob #ContractorPricing #HowToEstimateAJob #Covalenta","tags":["how to price a job","contractor pricing","how to estimate a job","pricing for contractors","overhead and profit","small business pricing","how to bid a job","Covalenta","hiring tips","home improvement tips"],"category_id":"26","default_language":"en","audio_language":"en","made_for_kids":false,"paid_promotion":false,"altered_or_synthetic_content":false,"media_url":"https://raw.githubusercontent.com/ramatladi/videosyndication/media/covalenta/2026-12-30/first-worker/cov-2026-12-30-video.mp4","sha256":"752ca1098caeed154e4caf94f464a8ac9e7410e2dd93947477a977dfb23a95de","thumbnail_url":"https://raw.githubusercontent.com/ramatladi/videosyndication/media/covalenta/2026-12-30/first-worker/cov-2026-12-30-video.jpg","thumbnail_sha256":"1832aab52fb8b7be7a8cc0f857cff98b94dd90768704af110b160a35c90a0b78","seconds":188.3,"speech_error_rate":0.021,"status":"ready"};
const COV_FIRST_ID=COV_FIRST.slug;
const COV_FIRST_MEDIA_ROOT='https://raw.githubusercontent.com/ramatladi/videosyndication/3c28a66ac50e7bab02558e3a6a864644c359141b/covalenta/2026-12-30/first-worker/';
const COV_FIRST_INDEX_SHA='fc422de797cdef31c16b90d7540a34d1abc5a83fffd4b05047b5d6d8ef2d827a';
const COV_FIRST_PART_SIZE=8*1024*1024;
const COV_FIRST_R2_KEY='covalenta/first-release/'+COV_FIRST_ID+'-'+COV_FIRST_INDEX_SHA.slice(0,12)+'.mp4';
const covFirstSQL=(env,sql,...args)=>env.DB.prepare(sql).bind(...args);
async function covFirstMedia(url,sha,limit,type){
  // The approved manifest pins the bytes. No credentials leave this Worker for GitHub.
  if(!url.startsWith(COV_FIRST_MEDIA_ROOT))throw Error('asset-url');
  const res=await fetch(url,{redirect:'manual',signal:AbortSignal.timeout(90000)});
  if(!res.ok)throw Error('asset-http-'+res.status);
  const value=res.headers.get('content-length'),len=value===null?null:Number(value);
  if(len!==null&&(!Number.isSafeInteger(len)||len<1||len>limit)){await res.body?.cancel();throw Error('asset-length');}
  // Cap the body even if the raw host doesn't provide Content-Length.
  const reader=res.body?.getReader();if(!reader)throw Error('asset-body');
  let pos=0,parts=[],out=len===null?null:new Uint8Array(len);
  for(;;){const {done,value}=await reader.read();if(done)break;
    if(pos+value.length>limit||(out&&pos+value.length>out.length)){await reader.cancel();throw Error('asset-length');}
    if(out)out.set(value,pos);else parts.push(value);pos+=value.length;
  }
  if(pos<1||(len!==null&&pos!==len))throw Error('asset-length');
  if(!out){out=new Uint8Array(pos);let i=0;for(const part of parts){out.set(part,i);i+=part.length;}parts=[];}
  const bytes=out.buffer;
  if(hexOf(await crypto.subtle.digest('SHA-256',bytes))!==sha)throw Error('asset-hash');
  if(type==='video'&&(bytes.byteLength<8||new TextDecoder().decode(new Uint8Array(bytes,4,4))!=='ftyp'))throw Error('asset-format');
  if(type==='thumbnail'&&(new Uint8Array(bytes,0,2)[0]!==255||new Uint8Array(bytes,0,2)[1]!==216))throw Error('asset-format');
  return bytes;
}
async function covFirstAssemble(env){
  const data=await covFirstMedia(COV_FIRST_MEDIA_ROOT+'index.json',COV_FIRST_INDEX_SHA,128*1024,'index');
  const idx=JSON.parse(new TextDecoder().decode(data));
  if(idx.channel_id!==COV_ID||idx.slug!==COV_FIRST_ID||idx.sha256!==COV_FIRST.sha256||!Number.isSafeInteger(idx.size)||idx.size<8||idx.size>512*1024*1024||!Array.isArray(idx.parts)||idx.parts.length!==Math.ceil(idx.size/COV_FIRST_PART_SIZE))throw Error('index-invalid');
  let total=0;
  for(let i=0;i<idx.parts.length;i++){
    const p=idx.parts[i],expected=Math.min(COV_FIRST_PART_SIZE,idx.size-total);
    if(p.name!=='part-'+String(i).padStart(3,'0')+'.bin'||p.size!==expected||!/^[a-f0-9]{64}$/.test(p.sha256))throw Error('index-part');
    total+=p.size;
  }
  if(total!==idx.size)throw Error('index-size');
  const upload=await env.MEDIA.createMultipartUpload(COV_FIRST_R2_KEY,{httpMetadata:{contentType:'video/mp4'}});
  try{
    const parts=[];
    for(let i=0;i<idx.parts.length;i++){
      const p=idx.parts[i],bytes=await covFirstMedia(COV_FIRST_MEDIA_ROOT+p.name,p.sha256,p.size,i===0?'video':'part');
      if(bytes.byteLength!==p.size)throw Error('part-length');
      parts.push(await upload.uploadPart(i+1,bytes));
    }
    const result=await upload.complete(parts);
    if(result.size!==idx.size)throw Error('r2-size');
  }catch(e){try{await upload.abort();}catch{}throw e;}
  const obj=await env.MEDIA.get(COV_FIRST_R2_KEY);
  if(obj?.size!==idx.size||!obj.body)throw Error('r2-read');
  return obj;
}
async function covFirstAccess(env){
  const grant=await readVault(env,COV_GRANT), c=await readVault(env,'config');
  if(grant?.channel!==COV_ID||!c?.client_id||!c?.client_secret)throw Error('grant');
  const t=await google('https://oauth2.googleapis.com/token',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({...c,grant_type:'refresh_token',refresh_token:grant.refresh_token})});
  if(typeof t.access_token!=='string'||!SCOPES.every(s=>t.scope?.split(' ').includes(s)))throw Error('scope');
  // Both the permanent ID and current handle must match, no other grant accepted.
  const auth={Authorization:'Bearer '+t.access_token};
  const d=await google('https://www.googleapis.com/youtube/v3/channels?part=id,snippet,contentDetails&mine=true',{headers:auth});
  const ch=d.items?.[0];
  if(d.items?.length!==1||d.nextPageToken||ch?.id!==COV_ID||ch.snippet?.customUrl?.toLowerCase()!==COV_HANDLE.toLowerCase()||!ch.contentDetails?.relatedPlaylists?.uploads)throw Error('identity');
  return {auth,uploads:ch.contentDetails.relatedPlaylists.uploads};
}
async function covFirstCheck(env,auth,vid){
  const q=(sql,...args)=>covFirstSQL(env,sql,...args);
  const out=await google('https://www.googleapis.com/youtube/v3/videos?part=snippet,status&id='+encodeURIComponent(vid),{headers:auth});
  const v=out.items?.[0];
  if(!v||v.id!==vid||v.snippet?.channelId!==COV_ID||v.snippet?.title!==COV_FIRST.title)throw Error('receipt-identity');
  if(v.status?.uploadStatus==='uploaded'&&v.status?.privacyStatus==='public')return;
  if(v.status?.uploadStatus!=='processed'||v.status?.privacyStatus!=='public'){await q("UPDATE covalenta_first_release SET status='review',note='video not public and processed',updated=? WHERE slug=? AND status='checking'",Date.now(),COV_FIRST_ID).run();return;}
  // Claim the thumbnail step atomically; no duplicate upload even if invocations overlap.
  const mark=await q("UPDATE covalenta_first_release SET status='thumbnail',note='public and processed; thumbnail pending',updated=? WHERE slug=? AND status='checking'",Date.now(),COV_FIRST_ID).run();
  if(mark.meta.changes!==1)return;
  let note='public and processed; thumbnail done';
  try{
    const img=await covFirstMedia(COV_FIRST_MEDIA_ROOT+'cov-2026-12-30-video.jpg',COV_FIRST.thumbnail_sha256,2*1024*1024,'thumbnail');
    await google('https://www.googleapis.com/upload/youtube/v3/thumbnails/set?uploadType=media&videoId='+encodeURIComponent(vid),{method:'POST',headers:{...auth,'Content-Type':'image/jpeg'},body:img});
  }catch{note='public and processed; thumbnail needs review';}
  await q("UPDATE covalenta_first_release SET status='public',note=?,updated=? WHERE slug=? AND status='thumbnail'",note,Date.now(),COV_FIRST_ID).run();
}
export async function covFirstTick(env){
  const q=(sql,...args)=>covFirstSQL(env,sql,...args);
  const row=await q('SELECT slug,status,video_id FROM covalenta_first_release WHERE slug=?',COV_FIRST_ID).first();
  if(!row||!['queued','checking'].includes(row.status))return;
  let stage='grant',claimed=false;
  try{
    const {auth,uploads}=await covFirstAccess(env);
    if(row.status==='checking'){stage='receipt';await covFirstCheck(env,auth,row.video_id);return;}
    stage='inventory';
    const list=await google('https://www.googleapis.com/youtube/v3/playlistItems?part=snippet,contentDetails&maxResults=50&playlistId='+encodeURIComponent(uploads),{headers:auth});
    if(!Array.isArray(list.items))throw Error('inventory');
    const matching=list.items.filter(v=>v.snippet?.title===COV_FIRST.title);
    if(matching.length){
      const vid=matching[0]?.contentDetails?.videoId;
      if(matching.length!==1||!/^[A-Za-z0-9_-]{11}$/.test(vid||''))throw Error('duplicate-review');
      const a=await q("UPDATE covalenta_first_release SET status='checking',video_id=?,note='existing exact title; adopted, not re-uploaded',updated=? WHERE slug=? AND status='queued'",vid,Date.now(),COV_FIRST_ID).run();
      if(a.meta.changes===1){stage='receipt';await covFirstCheck(env,auth,vid);}return;
    }
    // The public release is already quality-gated; verify its exact SHA-256 before any upload.
    stage='asset';
    const claim=await q("UPDATE covalenta_first_release SET status='sending',note='claimed before upload',updated=? WHERE slug=? AND status='queued'",Date.now(),COV_FIRST_ID).run();
    if(claim.meta.changes!==1)return;
    claimed=true;
    const obj=await covFirstAssemble(env);
    stage='send';
    const resource={snippet:{title:COV_FIRST.title,description:COV_FIRST.description,tags:COV_FIRST.tags,categoryId:COV_FIRST.category_id,defaultLanguage:COV_FIRST.default_language,defaultAudioLanguage:COV_FIRST.audio_language},status:{privacyStatus:'public',selfDeclaredMadeForKids:false,containsSyntheticMedia:false}};
    const init=await fetch('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',{method:'POST',headers:{...auth,'Content-Type':'application/json','X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':String(obj.size)},body:JSON.stringify(resource),redirect:'manual',signal:AbortSignal.timeout(30000)});
    const dest=new URL(init.headers.get('location')||'https://invalid');
    if(!init.ok||dest.origin!=='https://www.googleapis.com')throw Error('upload-init');
    const result=await google(dest.href,{method:'PUT',headers:{...auth,'Content-Type':'video/mp4','Content-Length':String(obj.size)},body:obj.body,signal:AbortSignal.timeout(180000)});
    const vid=result.id;
    if(!/^[A-Za-z0-9_-]{11}$/.test(vid||'')||(result.snippet?.channelId&&result.snippet.channelId!==COV_ID))throw Error('upload-result');
    await q("UPDATE covalenta_first_release SET status='checking',video_id=?,note='uploaded; processing check pending',updated=? WHERE slug=? AND status='sending'",vid,Date.now(),COV_FIRST_ID).run();
    stage='receipt';await covFirstCheck(env,auth,vid);
  }catch(e){
    // No repeat after an ambiguous send; browser/Studio review required before retry.
    if(stage==='receipt')return;
    await q("UPDATE covalenta_first_release SET status='review',note=?,updated=? WHERE slug=? AND status=?",'blocked at '+stage+((stage==='asset'&&/^(?:asset-(?:http-[1-5][0-9]{2}|url|length|body|hash|format)|index-(?:invalid|part|size)|part-length|r2-(?:size|read))$/.test(e?.message||''))?': '+e.message:''),Date.now(),COV_FIRST_ID,claimed?'sending':'queued').run();
  }
}

// Post-Quantum Cybersecurity Experts (formerly Quantum Cybersecurity): isolated enrollment with the existing Google client.
// Channel ID and handle must be pinned after the owner-authorized Studio rename.
const QCY_ID='UCSHzx2UADFeezlB2h3HKuyg';
const QCY_HANDLE='@postquantumcybersecurity';
const QCY_TITLE='Post-Quantum Cybersecurity Experts';
const QCY_ORIGIN='https://acne-youtube-automation.ramatladi-mphela.workers.dev';
const QCY_GRANT='quantum_cybersecurity_youtube';
async function qcyIdentity(token){
  const d=await google('https://www.googleapis.com/youtube/v3/channels?part=id,snippet,contentDetails&mine=true',{headers:{Authorization:'Bearer '+token}});
  const ch=d.items?.[0];
  if(d.items?.length!==1||d.nextPageToken||ch?.id!==QCY_ID||ch.snippet?.customUrl?.toLowerCase()!==QCY_HANDLE.toLowerCase()||ch.snippet?.title!==QCY_TITLE||!ch.contentDetails?.relatedPlaylists?.uploads)throw new SafeError('Google did not authorize exactly '+QCY_TITLE+'. No grant saved.',403);
  return ch.contentDetails.relatedPlaylists.uploads;
}
function qcyPage(connected){
  return new Response('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+QCY_TITLE+' | YouTube</title><style>body{font:17px system-ui;max-width:38rem;margin:12vh auto;padding:24px;color:#14354b}button{background:#164166;color:white;font:bold 16px system-ui;border:0;border-radius:8px;padding:16px 22px}</style><h1>'+QCY_TITLE+' YouTube</h1><p>'+(connected?'Connected. Cloud publishing is enabled.':'Connect only '+QCY_HANDLE+' to the existing Google publishing app. Select the corresponding brand account when Google prompts for a channel.')+'</p>'+(connected?'':'<form action="/quantum/connect" method="get"><button>Continue with Google</button></form>')+'<p><a href="https://www.youtube.com/channel/'+QCY_ID+'">View channel</a></p></html>',{headers:{...headers,'Content-Type':'text/html;charset=utf-8','X-Robots-Tag':'noindex','Content-Security-Policy':"default-src 'none'; style-src 'unsafe-inline'; form-action 'self' https://accounts.google.com; base-uri 'none'; frame-ancestors 'none'"}});
}
export async function qcyConnect(r,env,u){
  if(!/^UC[A-Za-z0-9_-]{22}$/.test(QCY_ID)||!/^@[A-Za-z0-9_.-]{3,30}$/.test(QCY_HANDLE))throw new SafeError('Quantum channel identity has not been configured',503);
  if(u.origin!==QCY_ORIGIN)throw new SafeError('Wrong host',403);
  if(r.method!=='GET')throw new SafeError('Method rejected',405);
  const connected=await readVault(env,QCY_GRANT);
  if(u.pathname==='/quantum')return qcyPage(connected?.channel===QCY_ID);
  if(connected?.channel===QCY_ID)return new Response(null,{status:303,headers:{...headers,Location:'/quantum'}});
  const c=await readVault(env,'config');
  if(!c?.client_id||!c.client_secret)throw new SafeError('Web client unavailable',503);
  if(u.pathname==='/quantum/connect'){
    const state='qcy.'+random(),verifier=random();
    const value=await seal(env,{state,verifier,expires:Date.now()+600000});
    const p=new URLSearchParams({client_id:c.client_id,redirect_uri:QCY_ORIGIN+'/oauth/callback',response_type:'code',scope:SCOPES.join(' '),state,code_challenge:await hash(verifier),code_challenge_method:'S256',access_type:'offline',prompt:'select_account consent'});
    return new Response(null,{status:303,headers:{...headers,'Set-Cookie':cookie('__Host-qcy',value,600),Location:'https://accounts.google.com/o/oauth2/v2/auth?'+p}});
  }
  if(u.pathname!=='/oauth/callback')throw new SafeError('Invalid request',400);
  const enc=getCookie(r,'__Host-qcy');
  if(!enc)throw new SafeError('Start again at /quantum in the same browser.');
  const grant=await unseal(env,enc);
  const code=u.searchParams.get('code');
  if(grant.expires<Date.now()||grant.state!==u.searchParams.get('state')||!grant.verifier||!code)throw new SafeError('Consent expired or cancelled. Restart at /quantum.');
  const t=await google('https://oauth2.googleapis.com/token',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({...c,grant_type:'authorization_code',code,code_verifier:grant.verifier,redirect_uri:QCY_ORIGIN+'/oauth/callback'})});
  if(typeof t.refresh_token!=='string'||typeof t.access_token!=='string'||!SCOPES.every(s=>t.scope?.split(' ').includes(s)))throw new SafeError('Offline read and upload permissions required. Restart at /quantum.');
  await qcyIdentity(t.access_token);
  await env.DB.prepare('INSERT OR IGNORE INTO vault(name,value) VALUES(?,?)').bind(QCY_GRANT,await seal(env,{channel:QCY_ID,refresh_token:t.refresh_token})).run();
  return new Response(null,{status:303,headers:{...headers,Location:'/quantum','Set-Cookie':cookie('__Host-qcy','',0)}});
}

// Trusted queue rows are inserted by authorized cloud administrators only.
// No public queue endpoint, no exposed access or refresh tokens.
const QCY_PART_SIZE=8*1024*1024;
const qcySQL=(env,sql,...args)=>env.DB.prepare(sql).bind(...args);
function qcyManifest(row){
  const m=JSON.parse(row.manifest);
  const sha=s=>typeof s==='string'&&/^[a-f0-9]{64}$/.test(s);
  if(!/^qcy-\d{4}-\d{2}-\d{2}-(video|short)-[a-z0-9-]{1,50}$/.test(row.slug)||m.slug!==row.slug||m.title!==row.title||
    m.channel_id!==QCY_ID||m.handle!==QCY_HANDLE||!['video','short'].includes(m.format)||!row.slug.includes('-'+m.format+'-')||typeof m.title!=='string'||m.title.length<6||m.title.length>100||
    typeof m.description!=='string'||m.description.length<100||m.description.length>5000||!Array.isArray(m.tags)||m.tags.some(x=>typeof x!=='string'||x.length>100)||m.tags.join(',').length>450||
    m.made_for_kids!==false||typeof m.altered_or_synthetic_content!=='boolean'||!sha(m.sha256)||!sha(m.index_sha256)||!sha(m.thumbnail_sha256)||!/^([0-9a-f]{40})$/.test(m.media_commit)||!Number.isSafeInteger(m.size)||m.size<8||m.size>512*1024*1024)throw Error('manifest-invalid');
  return m;
}
async function qcyMedia(root,name,digest,max,type){
  if(!/^(index\.json|thumbnail\.jpg|part-\d{3}\.bin)$/.test(name))throw Error('asset-name');
  const r=await fetch(root+name,{redirect:'manual',signal:AbortSignal.timeout(90000)});
  if(!r.ok)throw Error('asset-http-'+r.status);
  const value=r.headers.get('content-length'),len=value===null?null:Number(value);
  if(len!==null&&(!Number.isSafeInteger(len)||len<1||len>max)){await r.body?.cancel();throw Error('asset-size');}
  const reader=r.body?.getReader();if(!reader)throw Error('asset-body');
  let pos=0,parts=[],out=len===null?null:new Uint8Array(len);
  for(;;){const {done,value}=await reader.read();if(done)break;if(pos+value.length>max||(out&&pos+value.length>out.length)){await reader.cancel();throw Error('asset-size');}if(out)out.set(value,pos);else parts.push(value);pos+=value.length;}
  if(pos<1||(len!==null&&pos!==len))throw Error('asset-size');
  if(!out){out=new Uint8Array(pos);let i=0;for(const p of parts){out.set(p,i);i+=p.length;}}
  if(hexOf(await crypto.subtle.digest('SHA-256',out))!==digest)throw Error('asset-hash');
  if(type==='video'&&(out.length<8||new TextDecoder().decode(out.subarray(4,8))!=='ftyp'))throw Error('asset-format');
  if(type==='thumbnail'&&(out.length<1000||out[0]!==255||out[1]!==216))throw Error('asset-format');
  return out.buffer;
}
function qcyRoot(m){return 'https://raw.githubusercontent.com/ramatladi/videosyndication/'+m.media_commit+'/quantum-cybersecurity/'+m.slug.slice(4,14)+'/worker/'+m.slug+'/';}
async function qcyAssemble(env,m){
  const root=qcyRoot(m);
  const bytes=await qcyMedia(root,'index.json',m.index_sha256,128*1024,'index');
  const idx=JSON.parse(new TextDecoder().decode(bytes));
  if(idx.channel_id!==QCY_ID||idx.slug!==m.slug||idx.sha256!==m.sha256||idx.size!==m.size||!Array.isArray(idx.parts)||idx.parts.length!==Math.ceil(idx.size/QCY_PART_SIZE))throw Error('index-invalid');
  let total=0;
  for(let i=0;i<idx.parts.length;i++){
    const p=idx.parts[i],expected=Math.min(QCY_PART_SIZE,idx.size-total);
    if(p.name!=='part-'+String(i).padStart(3,'0')+'.bin'||p.size!==expected||!/^[a-f0-9]{64}$/.test(p.sha256))throw Error('index-part');total+=p.size;
  }
  if(total!==m.size)throw Error('index-size');
  const key='quantum-cybersecurity/verified/'+m.slug+'-'+m.index_sha256.slice(0,16)+'.mp4';
  const upload=await env.MEDIA.createMultipartUpload(key,{httpMetadata:{contentType:'video/mp4'}});
  try{const parts=[];for(let i=0;i<idx.parts.length;i++){const p=idx.parts[i];const b=await qcyMedia(root,p.name,p.sha256,p.size,i===0?'video':'part');if(b.byteLength!==p.size)throw Error('part-size');parts.push(await upload.uploadPart(i+1,b));}const result=await upload.complete(parts);if(result.size!==m.size)throw Error('r2-size');}catch(e){try{await upload.abort();}catch{}throw e;}
  const obj=await env.MEDIA.get(key);if(obj?.size!==m.size||!obj.body)throw Error('r2-read');return obj;
}
async function qcyAccess(env){
  const g=await readVault(env,QCY_GRANT),c=await readVault(env,'config');
  if(g?.channel!==QCY_ID||!c?.client_id||!c?.client_secret)throw Error('grant');
  const t=await google('https://oauth2.googleapis.com/token',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({...c,grant_type:'refresh_token',refresh_token:g.refresh_token})});
  if(typeof t.access_token!=='string'||!SCOPES.every(s=>t.scope?.split(' ').includes(s)))throw Error('scope');
  return {auth:{Authorization:'Bearer '+t.access_token},uploads:await qcyIdentity(t.access_token)};
}
async function qcyCheck(env,auth,m,vid){
  const q=(sql,...args)=>qcySQL(env,sql,...args);
  const out=await google('https://www.googleapis.com/youtube/v3/videos?part=snippet,status&id='+encodeURIComponent(vid),{headers:auth});
  const v=out.items?.[0];if(!v||v.id!==vid||v.snippet?.channelId!==QCY_ID||v.snippet?.title!==m.title)throw Error('receipt-identity');
  if(v.status?.uploadStatus==='uploaded'&&v.status?.privacyStatus==='public')return;
  if(v.status?.uploadStatus!=='processed'||v.status?.privacyStatus!=='public'){await q("UPDATE quantum_release SET status='review',note='video not public and processed',updated=? WHERE slug=? AND status='checking'",Date.now(),m.slug).run();return;}
  const mark=await q("UPDATE quantum_release SET status='thumbnail',note='public and processed; thumbnail pending',updated=? WHERE slug=? AND status='checking'",Date.now(),m.slug).run();if(mark.meta.changes!==1)return;
  let note='public and processed; thumbnail done';
  try{const img=await qcyMedia(qcyRoot(m),'thumbnail.jpg',m.thumbnail_sha256,2*1024*1024,'thumbnail');await google('https://www.googleapis.com/upload/youtube/v3/thumbnails/set?uploadType=media&videoId='+encodeURIComponent(vid),{method:'POST',headers:{...auth,'Content-Type':'image/jpeg'},body:img});}catch{note='public and processed; thumbnail needs review';}
  await q("UPDATE quantum_release SET status='public',note=?,updated=? WHERE slug=? AND status='thumbnail'",note,Date.now(),m.slug).run();
}
export async function qcyTick(env){
  const q=(sql,...args)=>qcySQL(env,sql,...args);
  const row=await q("SELECT slug,title,status,video_id,manifest FROM quantum_release WHERE status IN ('queued','checking') AND due<=? ORDER BY CASE WHEN status='checking' THEN 0 ELSE 1 END,due LIMIT 1",Date.now()).first();
  if(!row)return;
  let stage='manifest',claimed=false;
  try{
    const m=qcyManifest(row);stage='grant';
    const {auth,uploads}=await qcyAccess(env);
    if(row.status==='checking'){stage='receipt';await qcyCheck(env,auth,m,row.video_id);return;}
    stage='inventory';
    // Search the recent upload list; unique slugs/titles also enforced in the trusted D1 queue.
    const list=await google('https://www.googleapis.com/youtube/v3/playlistItems?part=snippet,contentDetails&maxResults=50&playlistId='+encodeURIComponent(uploads),{headers:auth});
    if(!Array.isArray(list.items))throw Error('inventory');
    const matches=list.items.filter(x=>x.snippet?.title===m.title);
    if(matches.length){const vid=matches[0]?.contentDetails?.videoId;if(matches.length!==1||!/^[A-Za-z0-9_-]{11}$/.test(vid||''))throw Error('duplicate-review');const a=await q("UPDATE quantum_release SET status='checking',video_id=?,note='existing exact title; adopted',updated=? WHERE slug=? AND status='queued'",vid,Date.now(),m.slug).run();if(a.meta.changes===1){stage='receipt';await qcyCheck(env,auth,m,vid);}return;}
    stage='asset';
    const claim=await q("UPDATE quantum_release SET status='sending',note='assembling verified media',updated=? WHERE slug=? AND status='queued'",Date.now(),m.slug).run();if(claim.meta.changes!==1)return;claimed=true;
    const obj=await qcyAssemble(env,m);stage='send';
    const resource={snippet:{title:m.title,description:m.description,tags:m.tags,categoryId:'28',defaultLanguage:'en',defaultAudioLanguage:'en'},status:{privacyStatus:'public',selfDeclaredMadeForKids:false,containsSyntheticMedia:m.altered_or_synthetic_content}};
    const init=await fetch('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',{method:'POST',headers:{...auth,'Content-Type':'application/json','X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':String(obj.size)},body:JSON.stringify(resource),redirect:'manual',signal:AbortSignal.timeout(30000)});
    const dest=new URL(init.headers.get('location')||'https://invalid');if(!init.ok||dest.origin!=='https://www.googleapis.com')throw Error('upload-init');
    const result=await google(dest.href,{method:'PUT',headers:{...auth,'Content-Type':'video/mp4','Content-Length':String(obj.size)},body:obj.body,signal:AbortSignal.timeout(180000)});
    const vid=result.id;if(!/^[A-Za-z0-9_-]{11}$/.test(vid||'')||(result.snippet?.channelId&&result.snippet.channelId!==QCY_ID))throw Error('upload-result');
    await q("UPDATE quantum_release SET status='checking',video_id=?,note='uploaded; processing check pending',updated=? WHERE slug=? AND status='sending'",vid,Date.now(),m.slug).run();stage='receipt';await qcyCheck(env,auth,m,vid);
  }catch(e){if(stage==='receipt')return;const detail=stage==='asset'&&/^(asset-(name|http-[1-5][0-9]{2}|size|body|hash|format)|index-(invalid|part|size)|part-size|r2-(size|read))$/.test(e?.message||'')?': '+e.message:'';await q("UPDATE quantum_release SET status='review',note=?,updated=? WHERE slug=? AND status=?",'blocked at '+stage+detail,Date.now(),row.slug,claimed?'sending':'queued').run();}
}

// Everything University Labs: isolated enrollment with the existing Google client.
// Channel ID and handle must be pinned after the owner-authorized Studio rename.
const EUL_ID='UCvIp_3tG6bFdWZs-voLvJIg';
const EUL_HANDLE='@everythinguniversitylabs';
const EUL_ORIGIN='https://acne-youtube-automation.ramatladi-mphela.workers.dev';
const EUL_GRANT='everything_university_labs_youtube';
async function eulIdentity(token){
  const d=await google('https://www.googleapis.com/youtube/v3/channels?part=id,snippet,contentDetails&mine=true',{headers:{Authorization:'Bearer '+token}});
  const ch=d.items?.[0];
  if(d.items?.length!==1||d.nextPageToken||ch?.id!==EUL_ID||ch.snippet?.customUrl?.toLowerCase()!==EUL_HANDLE.toLowerCase()||!['Everything University Labs','Universal Toys Children Channel - Coming Soon'].includes(ch.snippet?.title)||!ch.contentDetails?.relatedPlaylists?.uploads)throw new SafeError('Google did not authorize exactly Everything University Labs. No grant saved.',403);
  return ch.contentDetails.relatedPlaylists.uploads;
}
function eulPage(connected){
  return new Response('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Everything University Labs | YouTube</title><style>body{font:17px system-ui;max-width:38rem;margin:12vh auto;padding:24px;color:#14354b}button{background:#164166;color:white;font:bold 16px system-ui;border:0;border-radius:8px;padding:16px 22px}</style><h1>Everything University Labs YouTube</h1><p>'+(connected?'Connected. Private cloud uploads are enabled.':'Connect only '+EUL_HANDLE+' to the existing Google publishing app. Select the corresponding brand account when Google prompts for a channel (the old display name may still be Universal Toys Children Channel - Coming Soon).')+'</p>'+(connected?'':'<form action="/everything-labs/connect" method="get"><button>Continue with Google</button></form>')+'<p><a href="https://www.youtube.com/channel/'+EUL_ID+'">View channel</a></p></html>',{headers:{...headers,'Content-Type':'text/html;charset=utf-8','X-Robots-Tag':'noindex','Content-Security-Policy':"default-src 'none'; style-src 'unsafe-inline'; form-action 'self' https://accounts.google.com; base-uri 'none'; frame-ancestors 'none'"}});
}
export async function eulConnect(r,env,u){
  if(!/^UC[A-Za-z0-9_-]{22}$/.test(EUL_ID)||!/^@[A-Za-z0-9_.-]{3,30}$/.test(EUL_HANDLE))throw new SafeError('Everything University Labs channel identity has not been configured',503);
  if(u.origin!==EUL_ORIGIN)throw new SafeError('Wrong host',403);
  if(r.method!=='GET')throw new SafeError('Method rejected',405);
  const connected=await readVault(env,EUL_GRANT);
  if(u.pathname==='/everything-labs')return eulPage(connected?.channel===EUL_ID);
  if(connected?.channel===EUL_ID)return new Response(null,{status:303,headers:{...headers,Location:'/everything-labs'}});
  const c=await readVault(env,'config');
  if(!c?.client_id||!c.client_secret)throw new SafeError('Web client unavailable',503);
  if(u.pathname==='/everything-labs/connect'){
    const state='eul.'+random(),verifier=random();
    const value=await seal(env,{state,verifier,expires:Date.now()+600000});
    const p=new URLSearchParams({client_id:c.client_id,redirect_uri:EUL_ORIGIN+'/oauth/callback',response_type:'code',scope:SCOPES.join(' '),state,code_challenge:await hash(verifier),code_challenge_method:'S256',access_type:'offline',prompt:'select_account consent'});
    return new Response(null,{status:303,headers:{...headers,'Set-Cookie':cookie('__Host-eul',value,600),Location:'https://accounts.google.com/o/oauth2/v2/auth?'+p}});
  }
  if(u.pathname!=='/oauth/callback')throw new SafeError('Invalid request',400);
  const enc=getCookie(r,'__Host-eul');
  if(!enc)throw new SafeError('Start again at /everything-labs in the same browser.');
  const grant=await unseal(env,enc);
  const code=u.searchParams.get('code');
  if(grant.expires<Date.now()||grant.state!==u.searchParams.get('state')||!grant.verifier||!code)throw new SafeError('Consent expired or cancelled. Restart at /everything-labs.');
  const t=await google('https://oauth2.googleapis.com/token',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({...c,grant_type:'authorization_code',code,code_verifier:grant.verifier,redirect_uri:EUL_ORIGIN+'/oauth/callback'})});
  if(typeof t.refresh_token!=='string'||typeof t.access_token!=='string'||!SCOPES.every(s=>t.scope?.split(' ').includes(s)))throw new SafeError('Offline read and upload permissions required. Restart at /everything-labs.');
  await eulIdentity(t.access_token);
  await env.DB.prepare('INSERT OR IGNORE INTO vault(name,value) VALUES(?,?)').bind(EUL_GRANT,await seal(env,{channel:EUL_ID,refresh_token:t.refresh_token})).run();
  return new Response(null,{status:303,headers:{...headers,Location:'/everything-labs','Set-Cookie':cookie('__Host-eul','',0)}});
}
// Private-only cloud upload via the existing OAuth grant and private MEDIA binding.
// Candidate v3: EUL-only private multipart staging and zero-copy R2 streaming. NOT DEPLOYED.
// Replace the prior EUL queue only after Workers integration/plan verification.
// Requires Cloudflare crypto.DigestStream; no node compatibility flag or new binding.

const EUL_PART_SIZE=720*1024;
const EUL_MAX_SIZE=512*1024*1024;
// Eight legacy 720 KiB blobs = 5.625 MiB, above R2 multipart minimum of 5 MiB.
const EUL_UPLOAD_SIZE=8*EUL_PART_SIZE;
const EUL_MAX_RUN_MS=12*60*1000;
const eulSQL=(env,sql,...args)=>env.DB.prepare(sql).bind(...args);
const eulSHA=s=>typeof s==='string'&&/^[a-f0-9]{64}$/.test(s);
function eulManifest(row){
  const m=JSON.parse(row.manifest);
  if(!/^\d{4}-\d{2}-\d{2}-(video|short)(?:-[a-z0-9-]{1,40})?$/.test(row.slug)||m.slug!==row.slug||m.title!==row.title||m.channel_id!==EUL_ID||m.handle!==EUL_HANDLE||!['video','short'].includes(m.format)||row.slug.split('-')[3]!==m.format||m.privacy!=='private'||Object.hasOwn(m,'publishAt')||Object.hasOwn(m,'publish_at')||m.made_for_kids!==false||typeof m.altered_or_synthetic_content!=='boolean'||typeof m.title!=='string'||m.title.length<6||m.title.length>100||typeof m.description!=='string'||m.description.length<100||m.description.length>5000||!Array.isArray(m.tags)||m.tags.some(t=>typeof t!=='string'||t.length>100)||m.tags.join(',').length>450||!eulSHA(m.sha256)||!Number.isSafeInteger(m.size)||m.size<8||m.size>EUL_MAX_SIZE||m.thumbnail_sha256!==null&&!eulSHA(m.thumbnail_sha256))throw Error('manifest-invalid');
  return m;
}
function eulRoot(m){return 'everything-university-labs/stage/'+m.slug+'/';}
async function eulRead(env,key,size,max){
  const obj=await env.MEDIA.get(key);
  if(!obj||!Number.isSafeInteger(obj.size)||obj.size<1||obj.size>max||(size!==null&&obj.size!==size))throw Error('media-size');
  const bytes=await obj.arrayBuffer();
  if(bytes.byteLength!==obj.size)throw Error('media-size');
  return bytes;
}
function eulBudget(deadline){const remaining=deadline-Date.now();if(remaining<1000)throw Error('time-budget');return remaining;}
async function eulChunk(env,m,offset,deadline){
  if(!Number.isInteger(offset)||offset<0||offset>=m.size||offset%EUL_UPLOAD_SIZE!==0)throw Error('chunk-offset');
  const out=new Uint8Array(Math.min(EUL_UPLOAD_SIZE,m.size-offset)),root=eulRoot(m);
  // A single 5.625 MiB chunk is the largest explicit media allocation; reads are sequential to limit shared connection/memory contention.
  for(let pos=0;pos<out.length;){
    eulBudget(deadline);
    const promises=[];
    for(let n=0;n<1&&pos<out.length;n++){
      const idx=(offset+pos)/EUL_PART_SIZE,len=Math.min(EUL_PART_SIZE,out.length-pos),at=pos;
      promises.push(eulRead(env,root+'part-'+String(idx).padStart(3,'0')+'.bin',len,EUL_PART_SIZE).then(bytes=>out.set(new Uint8Array(bytes),at)));
      pos+=len;
    }
    await Promise.all(promises);
  }
  return out;
}
async function eulCompose(env,m,deadline){
  if(typeof crypto.DigestStream!=='function')throw Error('streaming-sha-unavailable');
  // Private, unique, EUL-scoped key; no public URL, no overwrites, no other channel storage.
  const key='everything-university-labs/verified/'+m.slug+'-'+m.sha256.slice(0,16)+'-'+crypto.randomUUID()+'.mp4';
  const upload=await env.MEDIA.createMultipartUpload(key,{httpMetadata:{contentType:'video/mp4'},customMetadata:{sha256:m.sha256,slug:m.slug,channel:EUL_ID}});
  const stream=new crypto.DigestStream('SHA-256'),writer=stream.getWriter(),parts=[],digest=stream.digest;
  digest.catch(()=>{});
  let complete=false;
  try{
    for(let pos=0,i=1;pos<m.size;pos+=EUL_UPLOAD_SIZE,i++){
      eulBudget(deadline);
      const bytes=await eulChunk(env,m,pos,deadline);
      if(!pos&&new TextDecoder().decode(bytes.subarray(4,8))!=='ftyp')throw Error('media-format');
      await writer.write(bytes);
      const part=await upload.uploadPart(i,bytes);
      if(part.partNumber!==i||typeof part.etag!=='string'||!part.etag)throw Error('multipart-part');
      parts.push(part);
    }
    await writer.close();
    if(hexOf(await digest)!==m.sha256)throw Error('media-hash');
    const obj=await upload.complete(parts);
    complete=true;
    if(obj.key!==key||obj.size!==m.size||!obj.etag||!obj.version)throw Error('multipart-result');
    return {key,size:obj.size,etag:obj.etag,version:obj.version};
  }catch(e){try{await writer.abort();}catch{}if(!complete){try{await upload.abort();}catch{}}throw e;}
}
async function eulObject(env,ref,m){
  const obj=await env.MEDIA.get(ref.key,{onlyIf:{etagMatches:ref.etag}});
  if(!obj?.body||obj.size!==m.size||obj.etag!==ref.etag||obj.version!==ref.version||obj.customMetadata?.sha256!==m.sha256||obj.customMetadata?.slug!==m.slug||obj.customMetadata?.channel!==EUL_ID){try{await obj?.body?.cancel();}catch{}throw Error('multipart-changed');}
  return obj;
}
async function eulVerifyObject(env,ref,m,deadline){
  // Independently read back the completed, precise object version and hash its full content.
  // No buffer: the R2 stream pipes directly through native streaming SHA-256.
  const obj=await eulObject(env,ref,m),stream=new crypto.DigestStream('SHA-256'),digest=stream.digest;
  digest.catch(()=>{});
  await obj.body.pipeTo(stream,{signal:AbortSignal.timeout(eulBudget(deadline))});
  if(hexOf(await digest)!==m.sha256)throw Error('multipart-hash');
}
function eulSession(location){
  let u;try{u=new URL(location);}catch{throw Error('upload-session');}
  // Never follow redirects or send a token to a different host/path.
  if(u.origin!=='https://www.googleapis.com'||u.username||u.password||u.hash||u.pathname!=='/upload/youtube/v3/videos'||u.searchParams.get('uploadType')!=='resumable'||u.searchParams.getAll('upload_id').length!==1||!u.searchParams.get('upload_id'))throw Error('upload-session');
  return u;
}
async function eulResult(res,m){
  if(res.status!==201)throw Error('upload-result');
  const v=await res.json();
  if(!/^[A-Za-z0-9_-]{11}$/.test(v.id||'')||v.snippet?.channelId!==EUL_ID||v.snippet?.title!==m.title||v.status?.privacyStatus!=='private'||v.status?.publishAt)throw Error('upload-result');
  return v.id;
}
async function eulSend(env,auth,m,ref,deadline){
  await eulVerifyObject(env,ref,m,deadline);
  const init=await fetch('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',{method:'POST',headers:{...auth,'Content-Type':'application/json','X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':String(m.size)},body:JSON.stringify(eulResource(m)),redirect:'manual',signal:AbortSignal.timeout(Math.min(30000,eulBudget(deadline)))});
  if(init.status!==200)throw Error('upload-init');
  const dest=eulSession(init.headers.get('location'));
  const obj=await eulObject(env,ref,m);
  let res;
  try{
    // R2 provides a known-length immutable object stream. This is the SAME direct
    // stream-to-YouTube approach already used by the existing QCY/Covalenta flows.
    res=await fetch(dest.href,{method:'PUT',headers:{...auth,'Content-Type':'video/mp4','Content-Length':String(m.size)},body:obj.body,redirect:'manual',signal:AbortSignal.timeout(Math.min(480000,eulBudget(deadline)))});
  }catch{try{await obj.body.cancel();}catch{}}
  if(!res||res.status>=500){
    // Read-only status probe of the same session. No data retries or new session.
    res=await fetch(dest.href,{method:'PUT',headers:{...auth,'Content-Length':'0','Content-Range':'bytes */'+m.size},body:new Uint8Array(0),redirect:'manual',signal:AbortSignal.timeout(Math.min(30000,eulBudget(deadline)))});
  }
  if(res.headers.has('retry-after')||res.status!==201)throw Error('upload-ambiguous');
  return eulResult(res,m);
}

// V3.1: fixed 4MiB resumable requests, each actual body is bounded and known-length.
// Reconciliation never uploads data, requeues or opens a new Google session.
const EUL_GOOGLE_CHUNK=4*1024*1024;
function eulSafeSendError(code){return Error(code);}
async function eulRange(env,ref,m,offset,length){
  const obj=await env.MEDIA.get(ref.key,{onlyIf:{etagMatches:ref.etag},range:{offset,length}});
  if(!obj?.body||obj.size!==m.size||obj.etag!==ref.etag||obj.version!==ref.version||obj.customMetadata?.sha256!==m.sha256||obj.customMetadata?.slug!==m.slug||obj.customMetadata?.channel!==EUL_ID)throw eulSafeSendError('range-object-changed');
  const b=await obj.arrayBuffer();if(b.byteLength!==length)throw eulSafeSendError('range-size');return b;
}
function eulAck(res,end){return res.status===308&&res.headers.get('range')==='bytes=0-'+(end-1);}
async function eulSendChunks(env,auth,m,ref,deadline){
  await eulVerifyObject(env,ref,m,deadline);
  const init=await fetch('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',{method:'POST',headers:{...auth,'Content-Type':'application/json','X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':String(m.size)},body:JSON.stringify(eulResource(m)),redirect:'manual',signal:AbortSignal.timeout(Math.min(30000,eulBudget(deadline)))});
  if(init.status!==200)throw eulSafeSendError('init-http-'+init.status);
  const dest=eulSession(init.headers.get('location'));
  for(let offset=0;offset<m.size;offset+=EUL_GOOGLE_CHUNK){
    const length=Math.min(EUL_GOOGLE_CHUNK,m.size-offset),end=offset+length,b=await eulRange(env,ref,m,offset,length);let res;
    try{res=await fetch(dest.href,{method:'PUT',headers:{...auth,'Content-Type':'video/mp4','Content-Length':String(length),'Content-Range':'bytes '+offset+'-'+(end-1)+'/'+m.size},body:b,redirect:'manual',signal:AbortSignal.timeout(Math.min(90000,eulBudget(deadline)))});}catch{}
    if(!res||res.status>=500){
      // Same-session status only; no repeat body, new session, or uncertain acknowledgement.
      try{res=await fetch(dest.href,{method:'PUT',headers:{...auth,'Content-Length':'0','Content-Range':'bytes */'+m.size},body:new Uint8Array(0),redirect:'manual',signal:AbortSignal.timeout(Math.min(30000,eulBudget(deadline)))});}catch{throw eulSafeSendError('probe-network');}
    }
    if(res.headers.has('retry-after'))throw eulSafeSendError('retry-after-'+res.status);
    if(end===m.size){if(![200,201].includes(res.status))throw eulSafeSendError('final-http-'+res.status);return eulResultV31(res,m);}
    if(!eulAck(res,end))throw eulSafeSendError('chunk-http-'+res.status);
  }
  throw eulSafeSendError('missing-final-receipt');
}
async function eulResultV31(res,m){
  if(![200,201].includes(res.status))throw eulSafeSendError('upload-result');
  const v=await res.json();if(!/^[A-Za-z0-9_-]{11}$/.test(v.id||'')||v.snippet?.channelId!==EUL_ID||v.snippet?.title!==m.title||v.status?.privacyStatus!=='private'||v.status?.publishAt)throw eulSafeSendError('upload-result');
  return v.id;
}
async function eulReconcile(env,row,auth,uploads){
  const q=(sql,...args)=>eulSQL(env,sql,...args),m=eulManifest(row);let next='',pages=0,matches=[];
  do{
    if(++pages>100)throw Error('inventory-too-large');
    const list=await google('https://www.googleapis.com/youtube/v3/playlistItems?part=snippet,contentDetails&maxResults=50&playlistId='+encodeURIComponent(uploads)+(next?'&pageToken='+encodeURIComponent(next):''),{headers:auth,signal:AbortSignal.timeout(30000)});
    if(!Array.isArray(list.items))throw Error('inventory');
    matches.push(...list.items.filter(x=>x.snippet?.title===m.title));next=list.nextPageToken||'';
  }while(next);
  if(matches.length!==1){
    await q("UPDATE eul_private_release SET note=?,updated=? WHERE slug=? AND status='review'",matches.length?'send ambiguous; duplicate-title review':'send ambiguous; no exact-title inventory receipt; do not retry',Date.now(),m.slug).run();return;
  }
  const vid=matches[0]?.contentDetails?.videoId;
  if(!/^[A-Za-z0-9_-]{11}$/.test(vid||''))throw Error('inventory-id');
  const data=await google('https://www.googleapis.com/youtube/v3/videos?part=snippet,status&id='+encodeURIComponent(vid),{headers:auth});
  const v=data.items?.[0];
  if(data.items?.length!==1||v.id!==vid||v.snippet?.channelId!==EUL_ID||v.snippet?.title!==m.title||v.snippet?.description!==m.description||v.status?.privacyStatus!=='private'||v.status?.publishAt)throw Error('reconcile-metadata');
  const lock=await q("UPDATE eul_private_release SET status='checking',video_id=?,note='recovered existing exact private title and description after ambiguous send',updated=? WHERE slug=? AND status='review'",vid,Date.now(),m.slug).run();
  if(lock.meta.changes===1)await eulCheck(env,auth,m,vid);
}
async function eulAccess(env){
  const g=await readVault(env,EUL_GRANT),c=await readVault(env,'config');
  if(g?.channel!==EUL_ID||!c?.client_id||!c.client_secret)throw Error('grant');
  const t=await google('https://oauth2.googleapis.com/token',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({...c,grant_type:'refresh_token',refresh_token:g.refresh_token})});
  if(typeof t.access_token!=='string'||!SCOPES.every(s=>t.scope?.split(' ').includes(s)))throw Error('scope');
  return {auth:{Authorization:'Bearer '+t.access_token},uploads:await eulIdentity(t.access_token)};
}
function eulResource(m){return {snippet:{title:m.title,description:m.description,tags:m.tags,categoryId:'27',defaultLanguage:'en',defaultAudioLanguage:'en'},status:{privacyStatus:'private',selfDeclaredMadeForKids:false,containsSyntheticMedia:m.altered_or_synthetic_content}};}
async function eulCheck(env,auth,m,vid){
  const q=(sql,...args)=>eulSQL(env,sql,...args);
  const d=await google('https://www.googleapis.com/youtube/v3/videos?part=snippet,status&id='+encodeURIComponent(vid),{headers:auth});
  const v=d.items?.[0];
  if(d.items?.length!==1||!v||v.id!==vid||v.snippet?.channelId!==EUL_ID||v.snippet?.title!==m.title||v.status?.privacyStatus!=='private'||v.status?.publishAt){await q("UPDATE eul_private_release SET status='review',note='receipt identity or privacy mismatch',updated=? WHERE slug=? AND status='checking'",Date.now(),m.slug).run();return;}
  if(v.status.uploadStatus==='uploaded')return;
  if(v.status.uploadStatus!=='processed'){await q("UPDATE eul_private_release SET status='review',note='not processed',updated=? WHERE slug=? AND status='checking'",Date.now(),m.slug).run();return;}
  const lock=await q("UPDATE eul_private_release SET status='thumbnail',note='private and processed; thumbnail pending',updated=? WHERE slug=? AND status='checking'",Date.now(),m.slug).run();if(lock.meta.changes!==1)return;
  let note='private and processed';
  if(m.thumbnail_sha256){try{
    const b=await eulRead(env,eulRoot(m)+'thumbnail.jpg',null,2*1024*1024),a=new Uint8Array(b);
    if(a[0]!==255||a[1]!==216||hexOf(await crypto.subtle.digest('SHA-256',b))!==m.thumbnail_sha256)throw Error('thumbnail-hash-format');
    await google('https://www.googleapis.com/upload/youtube/v3/thumbnails/set?uploadType=media&videoId='+encodeURIComponent(vid),{method:'POST',headers:{...auth,'Content-Type':'image/jpeg'},body:b});note+='; thumbnail done';
  }catch{note+='; thumbnail needs review';}}
  await q("UPDATE eul_private_release SET status='private',note=?,updated=? WHERE slug=? AND status='thumbnail'",note,Date.now(),m.slug).run();
}
async function eulOne(env,row,auth,uploads){
  const q=(sql,...args)=>eulSQL(env,sql,...args);let stage='manifest',claimed=false;const deadline=Date.now()+EUL_MAX_RUN_MS;
  try{
    const m=eulManifest(row);
    if(row.status==='checking'){stage='receipt';await eulCheck(env,auth,m,row.video_id);return;}
    stage='inventory';
    // Verify the entire accessible inventory (bounded); reject same-title rather than silently
    // associating a potentially different old video. Known checking receipts bypass inventory.
    let next='',pages=0;
    do{
      if(++pages>100)throw Error('inventory-too-large');
      const remaining=eulBudget(deadline);
      const list=await google('https://www.googleapis.com/youtube/v3/playlistItems?part=snippet,contentDetails&maxResults=50&playlistId='+encodeURIComponent(uploads)+(next?'&pageToken='+encodeURIComponent(next):''),{headers:auth,signal:AbortSignal.timeout(Math.min(30000,remaining))});
      if(!Array.isArray(list.items))throw Error('inventory');
      if(list.items.some(v=>v.snippet?.title===m.title))throw Error('duplicate-review');
      next=list.nextPageToken||'';
    }while(next);
    stage='asset';const lock=await q("UPDATE eul_private_release SET status='sending',note='claimed before upload',updated=? WHERE slug=? AND status='queued'",Date.now(),m.slug).run();if(lock.meta.changes!==1)return;claimed=true;
    const ref=await eulCompose(env,m,deadline);stage='send';
    const vid=await eulSendChunks(env,auth,m,ref,deadline);
    await q("UPDATE eul_private_release SET status='checking',video_id=?,note='uploaded; checking private processing',updated=? WHERE slug=? AND status='sending'",vid,Date.now(),m.slug).run();stage='receipt';await eulCheck(env,auth,m,vid);
  }catch(e){if(stage==='receipt')return;await q("UPDATE eul_private_release SET status='review',note=?,updated=? WHERE slug=? AND status=?",'blocked at '+stage+(stage==='send'&&/^(init-http-\d{3}|final-http-\d{3}|chunk-http-\d{3}|retry-after-\d{3}|range-object-changed|range-size|probe-network|upload-session|upload-result|missing-final-receipt|multipart-hash|multipart-changed)$/.test(e.message)?': '+e.message:''),Date.now(),row.slug,claimed?'sending':'queued').run();}
}
export async function eulTick(env){
  const q=(sql,...args)=>eulSQL(env,sql,...args);
  const rows=await q("SELECT slug,title,status,video_id,manifest FROM eul_private_release WHERE status IN ('queued','checking') AND due<=? ORDER BY CASE WHEN status='checking' THEN 0 ELSE 1 END,due LIMIT 1",Date.now()).all();
  const recovery=await q("SELECT slug,title,status,video_id,manifest FROM eul_private_release WHERE status='review' AND video_id IS NULL AND (note LIKE 'blocked at send%' OR note LIKE 'send ambiguous;%') ORDER BY updated LIMIT 1").all();
  if(!rows.results?.length&&!recovery.results?.length)return;
  if((await readVault(env,EUL_GRANT))?.channel!==EUL_ID)return;
  let access;try{access=await eulAccess(env);}catch{return;}
  for(const row of recovery.results||[]){try{await eulReconcile(env,row,access.auth,access.uploads);}catch{}}
  for(const row of rows.results||[])await eulOne(env,row,access.auth,access.uploads);
}


const MBZ_ID='UCWy_w12H95VkCzmQ4O1Kh5A';
const MBZ_HANDLE='@MercedesBenzPrincess';
const MBZ_ORIGIN='https://acne-youtube-automation.ramatladi-mphela.workers.dev';
const MBZ_GRANT='mercedes_benz_enthusiast_youtube';
async function mbzIdentity(token){
  const d=await google('https://www.googleapis.com/youtube/v3/channels?part=id,snippet,contentDetails&mine=true',{headers:{Authorization:'Bearer '+token}});
  const ch=d.items?.[0];
  if(d.items?.length!==1||d.nextPageToken||ch?.id!==MBZ_ID||ch.snippet?.customUrl?.toLowerCase()!==MBZ_HANDLE.toLowerCase()||ch.snippet?.title!=='Mercedes-Benz Princess'||!ch.contentDetails?.relatedPlaylists?.uploads)throw new SafeError('Google did not authorize exactly Mercedes-Benz enthusiast channel. No grant saved.',403);
  return ch.contentDetails.relatedPlaylists.uploads;
}
function mbzPage(connected){
  return new Response('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Mercedes-Benz enthusiast channel | YouTube</title><style>body{font:17px system-ui;max-width:38rem;margin:12vh auto;padding:24px;color:#14354b}button{background:#164166;color:white;font:bold 16px system-ui;border:0;border-radius:8px;padding:16px 22px}</style><h1>Mercedes-Benz enthusiast channel YouTube</h1><p>'+(connected?'Connected. Cloud publishing authorization is enrolled.':'Connect only '+MBZ_HANDLE+' to the existing Google publishing app. Select the corresponding brand account when Google prompts for a channel (current display name Mercedes-Benz Princess; no rename is performed).')+'</p>'+(connected?'':'<form action="/mercedes-benz/connect" method="get"><button>Continue with Google</button></form>')+'<p><a href="https://www.youtube.com/channel/'+MBZ_ID+'">View channel</a></p></html>',{headers:{...headers,'Content-Type':'text/html;charset=utf-8','X-Robots-Tag':'noindex','Content-Security-Policy':"default-src 'none'; style-src 'unsafe-inline'; form-action 'self' https://accounts.google.com; base-uri 'none'; frame-ancestors 'none'"}});
}
export async function mbzConnect(r,env,u){
  if(!/^UC[A-Za-z0-9_-]{22}$/.test(MBZ_ID)||!/^@[A-Za-z0-9_.-]{3,30}$/.test(MBZ_HANDLE))throw new SafeError('Mercedes-Benz enthusiast channel identity has not been configured',503);
  if(u.origin!==MBZ_ORIGIN)throw new SafeError('Wrong host',403);
  if(r.method!=='GET')throw new SafeError('Method rejected',405);
  const connected=await readVault(env,MBZ_GRANT);
  if(u.pathname==='/mercedes-benz')return mbzPage(connected?.channel===MBZ_ID);
  if(connected?.channel===MBZ_ID)return new Response(null,{status:303,headers:{...headers,Location:'/mercedes-benz'}});
  const c=await readVault(env,'config');
  if(!c?.client_id||!c.client_secret)throw new SafeError('Web client unavailable',503);
  if(u.pathname==='/mercedes-benz/connect'){
    const state='mbz.'+random(),verifier=random();
    const value=await seal(env,{state,verifier,expires:Date.now()+600000});
    const p=new URLSearchParams({client_id:c.client_id,redirect_uri:MBZ_ORIGIN+'/oauth/callback',response_type:'code',scope:SCOPES.join(' '),state,code_challenge:await hash(verifier),code_challenge_method:'S256',access_type:'offline',prompt:'select_account consent'});
    return new Response(null,{status:303,headers:{...headers,'Set-Cookie':cookie('__Host-mbz',value,600),Location:'https://accounts.google.com/o/oauth2/v2/auth?'+p}});
  }
  if(u.pathname!=='/oauth/callback')throw new SafeError('Invalid request',400);
  const enc=getCookie(r,'__Host-mbz');
  if(!enc)throw new SafeError('Start again at /mercedes-benz in the same browser.');
  const grant=await unseal(env,enc);
  const code=u.searchParams.get('code');
  if(grant.expires<Date.now()||grant.state!==u.searchParams.get('state')||!grant.verifier||!code)throw new SafeError('Consent expired or cancelled. Restart at /mercedes-benz.');
  const t=await google('https://oauth2.googleapis.com/token',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({...c,grant_type:'authorization_code',code,code_verifier:grant.verifier,redirect_uri:MBZ_ORIGIN+'/oauth/callback'})});
  if(typeof t.refresh_token!=='string'||typeof t.access_token!=='string'||!SCOPES.every(s=>t.scope?.split(' ').includes(s)))throw new SafeError('Offline read and upload permissions required. Restart at /mercedes-benz.');
  await mbzIdentity(t.access_token);
  const inserted=await env.DB.prepare('INSERT OR IGNORE INTO vault(name,value) VALUES(?,?)').bind(MBZ_GRANT,await seal(env,{channel:MBZ_ID,refresh_token:t.refresh_token})).run();
  if(inserted.meta?.changes!==1&&(await readVault(env,MBZ_GRANT))?.channel!==MBZ_ID)throw new SafeError('Connection conflict; no other grant changed.',409);
  return new Response(null,{status:303,headers:{...headers,Location:'/mercedes-benz','Set-Cookie':cookie('__Host-mbz','',0)}});
}

const MBZ_PART_SIZE=720*1024;
const MBZ_MAX_SIZE=512*1024*1024;
// Eight legacy 720 KiB blobs = 5.625 MiB, above R2 multipart minimum of 5 MiB.
const MBZ_UPLOAD_SIZE=8*MBZ_PART_SIZE;
const MBZ_MAX_RUN_MS=12*60*1000;
const mbzSQL=(env,sql,...args)=>env.DB.prepare(sql).bind(...args);
const mbzSHA=s=>typeof s==='string'&&/^[a-f0-9]{64}$/.test(s);
function mbzManifest(row){
  const m=JSON.parse(row.manifest);
  if(!/^\d{4}-\d{2}-\d{2}-(video|short)(?:-[a-z0-9-]{1,40})?$/.test(row.slug)||m.slug!==row.slug||m.title!==row.title||m.channel_id!==MBZ_ID||m.handle!==MBZ_HANDLE||!['video','short'].includes(m.format)||row.slug.split('-')[3]!==m.format||m.privacy!=='public'||!mbzSHA(m.qa_evidence_sha256)||Object.hasOwn(m,'publishAt')||Object.hasOwn(m,'publish_at')||m.made_for_kids!==false||typeof m.altered_or_synthetic_content!=='boolean'||typeof m.title!=='string'||m.title.length<6||m.title.length>100||typeof m.description!=='string'||m.description.length<100||m.description.length>5000||!Array.isArray(m.tags)||m.tags.some(t=>typeof t!=='string'||t.length>100)||m.tags.join(',').length>450||!mbzSHA(m.sha256)||!Number.isSafeInteger(m.size)||m.size<8||m.size>MBZ_MAX_SIZE||m.thumbnail_sha256!==null&&!mbzSHA(m.thumbnail_sha256))throw Error('manifest-invalid');
  return m;
}
function mbzRoot(m){return 'mercedes-benz-enthusiast/stage/'+m.slug+'/';}
async function mbzRead(env,key,size,max){
  const obj=await env.MEDIA.get(key);
  if(!obj||!Number.isSafeInteger(obj.size)||obj.size<1||obj.size>max||(size!==null&&obj.size!==size))throw Error('media-size');
  const bytes=await obj.arrayBuffer();
  if(bytes.byteLength!==obj.size)throw Error('media-size');
  return bytes;
}
function mbzBudget(deadline){const remaining=deadline-Date.now();if(remaining<1000)throw Error('time-budget');return remaining;}
async function mbzChunk(env,m,offset,deadline){
  if(!Number.isInteger(offset)||offset<0||offset>=m.size||offset%MBZ_UPLOAD_SIZE!==0)throw Error('chunk-offset');
  const out=new Uint8Array(Math.min(MBZ_UPLOAD_SIZE,m.size-offset)),root=mbzRoot(m);
  // A single 5.625 MiB chunk is the largest explicit media allocation; reads are sequential to limit shared connection/memory contention.
  for(let pos=0;pos<out.length;){
    mbzBudget(deadline);
    const promises=[];
    for(let n=0;n<1&&pos<out.length;n++){
      const idx=(offset+pos)/MBZ_PART_SIZE,len=Math.min(MBZ_PART_SIZE,out.length-pos),at=pos;
      promises.push(mbzRead(env,root+'part-'+String(idx).padStart(3,'0')+'.bin',len,MBZ_PART_SIZE).then(bytes=>out.set(new Uint8Array(bytes),at)));
      pos+=len;
    }
    await Promise.all(promises);
  }
  return out;
}
async function mbzCompose(env,m,deadline){
  if(typeof crypto.DigestStream!=='function')throw Error('streaming-sha-unavailable');
  // Private, unique, Mercedes-scoped key; no public URL, no overwrites, no other channel storage.
  const key='mercedes-benz-enthusiast/verified/'+m.slug+'-'+m.sha256.slice(0,16)+'-'+crypto.randomUUID()+'.mp4';
  const upload=await env.MEDIA.createMultipartUpload(key,{httpMetadata:{contentType:'video/mp4'},customMetadata:{sha256:m.sha256,slug:m.slug,channel:MBZ_ID}});
  const stream=new crypto.DigestStream('SHA-256'),writer=stream.getWriter(),parts=[],digest=stream.digest;
  digest.catch(()=>{});
  let complete=false;
  try{
    for(let pos=0,i=1;pos<m.size;pos+=MBZ_UPLOAD_SIZE,i++){
      mbzBudget(deadline);
      const bytes=await mbzChunk(env,m,pos,deadline);
      if(!pos&&new TextDecoder().decode(bytes.subarray(4,8))!=='ftyp')throw Error('media-format');
      await writer.write(bytes);
      const part=await upload.uploadPart(i,bytes);
      if(part.partNumber!==i||typeof part.etag!=='string'||!part.etag)throw Error('multipart-part');
      parts.push(part);
    }
    await writer.close();
    if(hexOf(await digest)!==m.sha256)throw Error('media-hash');
    const obj=await upload.complete(parts);
    complete=true;
    if(obj.key!==key||obj.size!==m.size||!obj.etag||!obj.version)throw Error('multipart-result');
    return {key,size:obj.size,etag:obj.etag,version:obj.version};
  }catch(e){try{await writer.abort();}catch{}if(!complete){try{await upload.abort();}catch{}}throw e;}
}
async function mbzObject(env,ref,m){
  const obj=await env.MEDIA.get(ref.key,{onlyIf:{etagMatches:ref.etag}});
  if(!obj?.body||obj.size!==m.size||obj.etag!==ref.etag||obj.version!==ref.version||obj.customMetadata?.sha256!==m.sha256||obj.customMetadata?.slug!==m.slug||obj.customMetadata?.channel!==MBZ_ID){try{await obj?.body?.cancel();}catch{}throw Error('multipart-changed');}
  return obj;
}
async function mbzVerifyObject(env,ref,m,deadline){
  // Independently read back the completed, precise object version and hash its full content.
  // No buffer: the R2 stream pipes directly through native streaming SHA-256.
  const obj=await mbzObject(env,ref,m),stream=new crypto.DigestStream('SHA-256'),digest=stream.digest;
  digest.catch(()=>{});
  await obj.body.pipeTo(stream,{signal:AbortSignal.timeout(mbzBudget(deadline))});
  if(hexOf(await digest)!==m.sha256)throw Error('multipart-hash');
}
function mbzSession(location){
  let u;try{u=new URL(location);}catch{throw Error('upload-session');}
  // Never follow redirects or send a token to a different host/path.
  if(u.origin!=='https://www.googleapis.com'||u.username||u.password||u.hash||u.pathname!=='/upload/youtube/v3/videos'||u.searchParams.get('uploadType')!=='resumable'||u.searchParams.getAll('upload_id').length!==1||!u.searchParams.get('upload_id'))throw Error('upload-session');
  return u;
}
// V3.1: fixed 4MiB resumable requests, each actual body is bounded and known-length.
// Reconciliation never uploads data, requeues or opens a new Google session.
const MBZ_GOOGLE_CHUNK=4*1024*1024;
function mbzSafeSendError(code){return Error(code);}
async function mbzRange(env,ref,m,offset,length){
  const obj=await env.MEDIA.get(ref.key,{onlyIf:{etagMatches:ref.etag},range:{offset,length}});
  if(!obj?.body||obj.size!==m.size||obj.etag!==ref.etag||obj.version!==ref.version||obj.customMetadata?.sha256!==m.sha256||obj.customMetadata?.slug!==m.slug||obj.customMetadata?.channel!==MBZ_ID)throw mbzSafeSendError('range-object-changed');
  const b=await obj.arrayBuffer();if(b.byteLength!==length)throw mbzSafeSendError('range-size');return b;
}
function mbzAck(res,end){return res.status===308&&res.headers.get('range')==='bytes=0-'+(end-1);}
async function mbzSendChunks(env,auth,m,ref,deadline){
  await mbzVerifyObject(env,ref,m,deadline);
  const init=await fetch('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',{method:'POST',headers:{...auth,'Content-Type':'application/json','X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':String(m.size)},body:JSON.stringify(mbzResource(m)),redirect:'manual',signal:AbortSignal.timeout(Math.min(30000,mbzBudget(deadline)))});
  if(init.status!==200)throw mbzSafeSendError('init-http-'+init.status);
  const dest=mbzSession(init.headers.get('location'));
  for(let offset=0;offset<m.size;offset+=MBZ_GOOGLE_CHUNK){
    const length=Math.min(MBZ_GOOGLE_CHUNK,m.size-offset),end=offset+length,b=await mbzRange(env,ref,m,offset,length);let res;
    try{res=await fetch(dest.href,{method:'PUT',headers:{...auth,'Content-Type':'video/mp4','Content-Length':String(length),'Content-Range':'bytes '+offset+'-'+(end-1)+'/'+m.size},body:b,redirect:'manual',signal:AbortSignal.timeout(Math.min(90000,mbzBudget(deadline)))});}catch{}
    if(!res||res.status>=500){
      // Same-session status only; no repeat body, new session, or uncertain acknowledgement.
      try{res=await fetch(dest.href,{method:'PUT',headers:{...auth,'Content-Length':'0','Content-Range':'bytes */'+m.size},body:new Uint8Array(0),redirect:'manual',signal:AbortSignal.timeout(Math.min(30000,mbzBudget(deadline)))});}catch{throw mbzSafeSendError('probe-network');}
    }
    if(res.headers.has('retry-after'))throw mbzSafeSendError('retry-after-'+res.status);
    if(end===m.size){if(![200,201].includes(res.status))throw mbzSafeSendError('final-http-'+res.status);return mbzResultV31(res,m);}
    if(!mbzAck(res,end))throw mbzSafeSendError('chunk-http-'+res.status);
  }
  throw mbzSafeSendError('missing-final-receipt');
}
async function mbzResultV31(res,m){
  if(![200,201].includes(res.status))throw mbzSafeSendError('upload-result');
  const v=await res.json();if(!/^[A-Za-z0-9_-]{11}$/.test(v.id||'')||v.snippet?.channelId!==MBZ_ID||v.snippet?.title!==m.title||v.snippet?.description!==m.description||v.status?.publishAt)throw mbzSafeSendError('upload-result');
  return v.id;
}
async function mbzReconcile(env,row,auth,uploads){
  const q=(sql,...args)=>mbzSQL(env,sql,...args),m=mbzManifest(row);let next='',pages=0,matches=[];
  do{
    if(++pages>100)throw Error('inventory-too-large');
    const list=await google('https://www.googleapis.com/youtube/v3/playlistItems?part=snippet,contentDetails&maxResults=50&playlistId='+encodeURIComponent(uploads)+(next?'&pageToken='+encodeURIComponent(next):''),{headers:auth,signal:AbortSignal.timeout(30000)});
    if(!Array.isArray(list.items))throw Error('inventory');
    matches.push(...list.items.filter(x=>x.snippet?.title===m.title));next=list.nextPageToken||'';
  }while(next);
  if(matches.length!==1){
    await q("UPDATE mbzp_public_release SET note=?,updated=? WHERE slug=? AND status='review'",matches.length?'send ambiguous; duplicate-title review':'send ambiguous; no exact-title inventory receipt; do not retry',Date.now(),m.slug).run();return;
  }
  const vid=matches[0]?.contentDetails?.videoId;
  if(!/^[A-Za-z0-9_-]{11}$/.test(vid||''))throw Error('inventory-id');
  const data=await google('https://www.googleapis.com/youtube/v3/videos?part=snippet,status&id='+encodeURIComponent(vid),{headers:auth});
  const v=data.items?.[0];
  if(data.items?.length!==1||v.id!==vid||v.snippet?.channelId!==MBZ_ID||v.snippet?.title!==m.title||v.snippet?.description!==m.description||v.status?.privacyStatus!=='public'||v.status?.publishAt)throw Error('reconcile-metadata');
  const lock=await q("UPDATE mbzp_public_release SET status='checking',video_id=?,note='recovered existing exact public title and description after ambiguous send',updated=? WHERE slug=? AND status='review'",vid,Date.now(),m.slug).run();
  if(lock.meta.changes===1)await mbzCheck(env,auth,m,vid);
}
async function mbzAccess(env){
  const g=await readVault(env,MBZ_GRANT),c=await readVault(env,'config');
  if(g?.channel!==MBZ_ID||!c?.client_id||!c.client_secret)throw Error('grant');
  const t=await google('https://oauth2.googleapis.com/token',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({...c,grant_type:'refresh_token',refresh_token:g.refresh_token})});
  if(typeof t.access_token!=='string'||!SCOPES.every(s=>t.scope?.split(' ').includes(s)))throw Error('scope');
  return {auth:{Authorization:'Bearer '+t.access_token},uploads:await mbzIdentity(t.access_token)};
}
function mbzResource(m){return {snippet:{title:m.title,description:m.description,tags:m.tags,categoryId:'2',defaultLanguage:'en',defaultAudioLanguage:'en'},status:{privacyStatus:'public',selfDeclaredMadeForKids:false,containsSyntheticMedia:m.altered_or_synthetic_content}};}
async function mbzCheck(env,auth,m,vid){
  const q=(sql,...args)=>mbzSQL(env,sql,...args);
  const d=await google('https://www.googleapis.com/youtube/v3/videos?part=snippet,status&id='+encodeURIComponent(vid),{headers:auth});
  const v=d.items?.[0];
  if(d.items?.length!==1||!v||v.id!==vid||v.snippet?.channelId!==MBZ_ID||v.snippet?.title!==m.title||v.snippet?.description!==m.description||v.status?.privacyStatus!=='public'||v.status?.publishAt){await q("UPDATE mbzp_public_release SET status='review',note='receipt identity or privacy mismatch',updated=? WHERE slug=? AND status='checking'",Date.now(),m.slug).run();return;}
  if(v.status.uploadStatus==='uploaded')return;
  if(v.status.uploadStatus!=='processed'){await q("UPDATE mbzp_public_release SET status='review',note='not processed',updated=? WHERE slug=? AND status='checking'",Date.now(),m.slug).run();return;}
  const lock=await q("UPDATE mbzp_public_release SET status='thumbnail',note='public and processed; thumbnail pending',updated=? WHERE slug=? AND status='checking'",Date.now(),m.slug).run();if(lock.meta.changes!==1)return;
  let note='public and processed';
  if(m.thumbnail_sha256){try{
    const b=await mbzRead(env,mbzRoot(m)+'thumbnail.jpg',null,2*1024*1024),a=new Uint8Array(b);
    if(a[0]!==255||a[1]!==216||hexOf(await crypto.subtle.digest('SHA-256',b))!==m.thumbnail_sha256)throw Error('thumbnail-hash-format');
    await google('https://www.googleapis.com/upload/youtube/v3/thumbnails/set?uploadType=media&videoId='+encodeURIComponent(vid),{method:'POST',headers:{...auth,'Content-Type':'image/jpeg'},body:b});note+='; thumbnail done';
  }catch{note+='; thumbnail needs review';}}
  await q("UPDATE mbzp_public_release SET status='public',note=?,updated=? WHERE slug=? AND status='thumbnail'",note,Date.now(),m.slug).run();
}
async function mbzOne(env,row,auth,uploads){
  const q=(sql,...args)=>mbzSQL(env,sql,...args);let stage='manifest',claimed=false;const deadline=Date.now()+MBZ_MAX_RUN_MS;
  try{
    const m=mbzManifest(row);
    const qa=await q('SELECT slug FROM mbzp_public_approvals WHERE slug=? AND manifest=?',row.slug,row.manifest).first();if(!qa)throw Error('qa-gate');
    if(row.status==='checking'){stage='receipt';await mbzCheck(env,auth,m,row.video_id);return;}
    stage='inventory';
    // Verify the entire accessible inventory (bounded); reject same-title rather than silently
    // associating a potentially different old video. Known checking receipts bypass inventory.
    let next='',pages=0;
    do{
      if(++pages>100)throw Error('inventory-too-large');
      const remaining=mbzBudget(deadline);
      const list=await google('https://www.googleapis.com/youtube/v3/playlistItems?part=snippet,contentDetails&maxResults=50&playlistId='+encodeURIComponent(uploads)+(next?'&pageToken='+encodeURIComponent(next):''),{headers:auth,signal:AbortSignal.timeout(Math.min(30000,remaining))});
      if(!Array.isArray(list.items))throw Error('inventory');
      if(list.items.some(v=>v.snippet?.title===m.title))throw Error('duplicate-review');
      next=list.nextPageToken||'';
    }while(next);
    stage='asset';const lock=await q("UPDATE mbzp_public_release SET status='sending',note='claimed before upload',updated=? WHERE slug=? AND status='queued'",Date.now(),m.slug).run();if(lock.meta.changes!==1)return;claimed=true;
    const ref=await mbzCompose(env,m,deadline);stage='send';
    const vid=await mbzSendChunks(env,auth,m,ref,deadline);
    await q("UPDATE mbzp_public_release SET status='checking',video_id=?,note='uploaded; checking public processing',updated=? WHERE slug=? AND status='sending'",vid,Date.now(),m.slug).run();stage='receipt';await mbzCheck(env,auth,m,vid);
  }catch(e){if(stage==='receipt')return;await q("UPDATE mbzp_public_release SET status='review',note=?,updated=? WHERE slug=? AND status=?",'blocked at '+stage+(stage==='send'&&/^(init-http-\d{3}|final-http-\d{3}|chunk-http-\d{3}|retry-after-\d{3}|range-object-changed|range-size|probe-network|upload-session|upload-result|missing-final-receipt|multipart-hash|multipart-changed)$/.test(e.message)?': '+e.message:''),Date.now(),row.slug,claimed?'sending':'queued').run();}
}
export async function mbzTick(env){
  const q=(sql,...args)=>mbzSQL(env,sql,...args);
  const rows=await q("SELECT slug,title,status,video_id,manifest FROM mbzp_public_release WHERE status IN ('queued','checking') AND due<=? ORDER BY CASE WHEN status='checking' THEN 0 ELSE 1 END,due LIMIT 1",Date.now()).all();
  const recovery=await q("SELECT slug,title,status,video_id,manifest FROM mbzp_public_release WHERE status='review' AND video_id IS NULL AND (note LIKE 'blocked at send%' OR note LIKE 'send ambiguous;%') ORDER BY updated LIMIT 1").all();
  if(!rows.results?.length&&!recovery.results?.length)return;
  if((await readVault(env,MBZ_GRANT))?.channel!==MBZ_ID)return;
  let access;try{access=await mbzAccess(env);}catch{return;}
  for(const row of recovery.results||[]){try{await mbzReconcile(env,row,access.auth,access.uploads);}catch{}}
  for(const row of rows.results||[])await mbzOne(env,row,access.auth,access.uploads);
}

const USEC_ID='UCT7WKlDSzORP8QFG0asECBA';
const USEC_HANDLE='@usapersonaleconomics';
const USEC_ORIGIN='https://acne-youtube-automation.ramatladi-mphela.workers.dev';
const USEC_GRANT='usa_personal_economics_youtube';
async function usecIdentity(token){
  const d=await google('https://www.googleapis.com/youtube/v3/channels?part=id,snippet,contentDetails&mine=true',{headers:{Authorization:'Bearer '+token}});
  const ch=d.items?.[0];
  if(d.items?.length!==1||d.nextPageToken||ch?.id!==USEC_ID||ch.snippet?.customUrl?.toLowerCase()!==USEC_HANDLE.toLowerCase()||ch.snippet?.title!=='United States of America Personal Economics'||!ch.contentDetails?.relatedPlaylists?.uploads)throw new SafeError('Google did not authorize exactly United States of America Personal Economics. No grant saved.',403);
  return ch.contentDetails.relatedPlaylists.uploads;
}
function usecPage(connected){
  return new Response('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>United States of America Personal Economics | YouTube</title><style>body{font:17px system-ui;max-width:38rem;margin:12vh auto;padding:24px;color:#14354b}button{background:#164166;color:white;font:bold 16px system-ui;border:0;border-radius:8px;padding:16px 22px}</style><h1>United States of America Personal Economics YouTube</h1><p>'+(connected?'Connected. Cloud publishing authorization is enrolled.':'Connect only '+USEC_HANDLE+' to the existing Google publishing app. Select the corresponding brand account when Google prompts for a channel (current display name United States of America Personal Economics; no rename is performed).')+'</p>'+(connected?'':'<form action="/usa-personal-economics/connect" method="get"><button>Continue with Google</button></form>')+'<p><a href="https://www.youtube.com/channel/'+USEC_ID+'">View channel</a></p></html>',{headers:{...headers,'Content-Type':'text/html;charset=utf-8','X-Robots-Tag':'noindex','Content-Security-Policy':"default-src 'none'; style-src 'unsafe-inline'; form-action 'self' https://accounts.google.com; base-uri 'none'; frame-ancestors 'none'"}});
}
export async function usecConnect(r,env,u){
  if(!/^UC[A-Za-z0-9_-]{22}$/.test(USEC_ID)||!/^@[A-Za-z0-9_.-]{3,30}$/.test(USEC_HANDLE))throw new SafeError('United States of America Personal Economics identity has not been configured',503);
  if(u.origin!==USEC_ORIGIN)throw new SafeError('Wrong host',403);
  if(r.method!=='GET')throw new SafeError('Method rejected',405);
  const connected=await readVault(env,USEC_GRANT);
  if(u.pathname==='/usa-personal-economics')return usecPage(connected?.channel===USEC_ID);
  if(connected?.channel===USEC_ID)return new Response(null,{status:303,headers:{...headers,Location:'/usa-personal-economics'}});
  const c=await readVault(env,'config');
  if(!c?.client_id||!c.client_secret)throw new SafeError('Web client unavailable',503);
  if(u.pathname==='/usa-personal-economics/connect'){
    const state='usec.'+random(),verifier=random();
    const value=await seal(env,{state,verifier,expires:Date.now()+600000});
    const p=new URLSearchParams({client_id:c.client_id,redirect_uri:USEC_ORIGIN+'/oauth/callback',response_type:'code',scope:SCOPES.join(' '),state,code_challenge:await hash(verifier),code_challenge_method:'S256',access_type:'offline',prompt:'select_account consent'});
    return new Response(null,{status:303,headers:{...headers,'Set-Cookie':cookie('__Host-usec',value,600),Location:'https://accounts.google.com/o/oauth2/v2/auth?'+p}});
  }
  if(u.pathname!=='/oauth/callback')throw new SafeError('Invalid request',400);
  const enc=getCookie(r,'__Host-usec');
  if(!enc)throw new SafeError('Start again at /usa-personal-economics in the same browser.');
  const grant=await unseal(env,enc);
  const code=u.searchParams.get('code');
  if(grant.expires<Date.now()||grant.state!==u.searchParams.get('state')||!grant.verifier||!code)throw new SafeError('Consent expired or cancelled. Restart at /usa-personal-economics.');
  const t=await google('https://oauth2.googleapis.com/token',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({...c,grant_type:'authorization_code',code,code_verifier:grant.verifier,redirect_uri:USEC_ORIGIN+'/oauth/callback'})});
  if(typeof t.refresh_token!=='string'||!t.refresh_token.trim()||typeof t.access_token!=='string'||!t.access_token.trim()||!SCOPES.every(s=>t.scope?.split(' ').includes(s)))throw new SafeError('Offline read and upload permissions required. Restart at /usa-personal-economics.');
  await usecIdentity(t.access_token);
  const inserted=await env.DB.prepare('INSERT OR IGNORE INTO vault(name,value) VALUES(?,?)').bind(USEC_GRANT,await seal(env,{channel:USEC_ID,refresh_token:t.refresh_token})).run();
  if(inserted.meta?.changes!==1&&(await readVault(env,USEC_GRANT))?.channel!==USEC_ID)throw new SafeError('Connection conflict; no other grant changed.',409);
  return new Response(null,{status:303,headers:{...headers,Location:'/usa-personal-economics','Set-Cookie':cookie('__Host-usec','',0)}});
}

const USEC_PART_SIZE=720*1024;
const USEC_MAX_SIZE=512*1024*1024;
// Eight legacy 720 KiB blobs = 5.625 MiB, above R2 multipart minimum of 5 MiB.
const USEC_UPLOAD_SIZE=8*USEC_PART_SIZE;
const USEC_MAX_RUN_MS=12*60*1000;
const usecSQL=(env,sql,...args)=>env.DB.prepare(sql).bind(...args);
const usecSHA=s=>typeof s==='string'&&/^[a-f0-9]{64}$/.test(s);
function usecManifest(row){
  const m=JSON.parse(row.manifest);
  if(!/^\d{4}-\d{2}-\d{2}-(video|short)(?:-[a-z0-9-]{1,40})?$/.test(row.slug)||m.slug!==row.slug||m.title!==row.title||m.channel_id!==USEC_ID||m.handle!==USEC_HANDLE||!['video','short'].includes(m.format)||row.slug.split('-')[3]!==m.format||m.privacy!=='public'||!usecSHA(m.qa_evidence_sha256)||Object.hasOwn(m,'publishAt')||Object.hasOwn(m,'publish_at')||m.made_for_kids!==false||typeof m.altered_or_synthetic_content!=='boolean'||typeof m.title!=='string'||m.title.length<6||m.title.length>100||typeof m.description!=='string'||m.description.length<100||m.description.length>5000||!Array.isArray(m.tags)||m.tags.some(t=>typeof t!=='string'||t.length>100)||m.tags.join(',').length>450||!usecSHA(m.sha256)||!Number.isSafeInteger(m.size)||m.size<8||m.size>USEC_MAX_SIZE||m.thumbnail_sha256!==null&&!usecSHA(m.thumbnail_sha256))throw Error('manifest-invalid');
  return m;
}
function usecRoot(m){return 'usa-personal-economics/stage/'+m.slug+'/';}
async function usecRead(env,key,size,max){
  const obj=await env.MEDIA.get(key);
  if(!obj||!Number.isSafeInteger(obj.size)||obj.size<1||obj.size>max||(size!==null&&obj.size!==size))throw Error('media-size');
  const bytes=await obj.arrayBuffer();
  if(bytes.byteLength!==obj.size)throw Error('media-size');
  return bytes;
}
function usecBudget(deadline){const remaining=deadline-Date.now();if(remaining<1000)throw Error('time-budget');return remaining;}
async function usecChunk(env,m,offset,deadline){
  if(!Number.isInteger(offset)||offset<0||offset>=m.size||offset%USEC_UPLOAD_SIZE!==0)throw Error('chunk-offset');
  const out=new Uint8Array(Math.min(USEC_UPLOAD_SIZE,m.size-offset)),root=usecRoot(m);
  // A single 5.625 MiB chunk is the largest explicit media allocation; reads are sequential to limit shared connection/memory contention.
  for(let pos=0;pos<out.length;){
    usecBudget(deadline);
    const promises=[];
    for(let n=0;n<1&&pos<out.length;n++){
      const idx=(offset+pos)/USEC_PART_SIZE,len=Math.min(USEC_PART_SIZE,out.length-pos),at=pos;
      promises.push(usecRead(env,root+'part-'+String(idx).padStart(3,'0')+'.bin',len,USEC_PART_SIZE).then(bytes=>out.set(new Uint8Array(bytes),at)));
      pos+=len;
    }
    await Promise.all(promises);
  }
  return out;
}
async function usecCompose(env,m,deadline){
  if(typeof crypto.DigestStream!=='function')throw Error('streaming-sha-unavailable');
  // Private, unique, USA economics-scoped key; no public URL, no overwrites, no other channel storage.
  const key='usa-personal-economics/verified/'+m.slug+'-'+m.sha256.slice(0,16)+'-'+crypto.randomUUID()+'.mp4';
  const upload=await env.MEDIA.createMultipartUpload(key,{httpMetadata:{contentType:'video/mp4'},customMetadata:{sha256:m.sha256,slug:m.slug,channel:USEC_ID}});
  const stream=new crypto.DigestStream('SHA-256'),writer=stream.getWriter(),parts=[],digest=stream.digest;
  digest.catch(()=>{});
  let complete=false;
  try{
    for(let pos=0,i=1;pos<m.size;pos+=USEC_UPLOAD_SIZE,i++){
      usecBudget(deadline);
      const bytes=await usecChunk(env,m,pos,deadline);
      if(!pos&&new TextDecoder().decode(bytes.subarray(4,8))!=='ftyp')throw Error('media-format');
      await writer.write(bytes);
      const part=await upload.uploadPart(i,bytes);
      if(part.partNumber!==i||typeof part.etag!=='string'||!part.etag)throw Error('multipart-part');
      parts.push(part);
    }
    await writer.close();
    if(hexOf(await digest)!==m.sha256)throw Error('media-hash');
    const obj=await upload.complete(parts);
    complete=true;
    if(obj.key!==key||obj.size!==m.size||!obj.etag||!obj.version)throw Error('multipart-result');
    return {key,size:obj.size,etag:obj.etag,version:obj.version};
  }catch(e){try{await writer.abort();}catch{}if(!complete){try{await upload.abort();}catch{}}throw e;}
}
async function usecObject(env,ref,m){
  const obj=await env.MEDIA.get(ref.key,{onlyIf:{etagMatches:ref.etag}});
  if(!obj?.body||obj.size!==m.size||obj.etag!==ref.etag||obj.version!==ref.version||obj.customMetadata?.sha256!==m.sha256||obj.customMetadata?.slug!==m.slug||obj.customMetadata?.channel!==USEC_ID){try{await obj?.body?.cancel();}catch{}throw Error('multipart-changed');}
  return obj;
}
async function usecVerifyObject(env,ref,m,deadline){
  // Independently read back the completed, precise object version and hash its full content.
  // No buffer: the R2 stream pipes directly through native streaming SHA-256.
  const obj=await usecObject(env,ref,m),stream=new crypto.DigestStream('SHA-256'),digest=stream.digest;
  digest.catch(()=>{});
  await obj.body.pipeTo(stream,{signal:AbortSignal.timeout(usecBudget(deadline))});
  if(hexOf(await digest)!==m.sha256)throw Error('multipart-hash');
}
function usecSession(location){
  let u;try{u=new URL(location);}catch{throw Error('upload-session');}
  // Never follow redirects or send a token to a different host/path.
  if(u.origin!=='https://www.googleapis.com'||u.username||u.password||u.hash||u.pathname!=='/upload/youtube/v3/videos'||u.searchParams.get('uploadType')!=='resumable'||u.searchParams.getAll('upload_id').length!==1||!u.searchParams.get('upload_id'))throw Error('upload-session');
  return u;
}
// V3.1: fixed 4MiB resumable requests, each actual body is bounded and known-length.
// Reconciliation never uploads data, requeues or opens a new Google session.
const USEC_GOOGLE_CHUNK=4*1024*1024;
function usecSafeSendError(code){return Error(code);}
async function usecRange(env,ref,m,offset,length){
  const obj=await env.MEDIA.get(ref.key,{onlyIf:{etagMatches:ref.etag},range:{offset,length}});
  if(!obj?.body||obj.size!==m.size||obj.etag!==ref.etag||obj.version!==ref.version||obj.customMetadata?.sha256!==m.sha256||obj.customMetadata?.slug!==m.slug||obj.customMetadata?.channel!==USEC_ID)throw usecSafeSendError('range-object-changed');
  const b=await obj.arrayBuffer();if(b.byteLength!==length)throw usecSafeSendError('range-size');return b;
}
function usecAck(res,end){return res.status===308&&res.headers.get('range')==='bytes=0-'+(end-1);}
async function usecSendChunks(env,auth,m,ref,deadline){
  await usecVerifyObject(env,ref,m,deadline);
  const init=await fetch('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',{method:'POST',headers:{...auth,'Content-Type':'application/json','X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':String(m.size)},body:JSON.stringify(usecResource(m)),redirect:'manual',signal:AbortSignal.timeout(Math.min(30000,usecBudget(deadline)))});
  if(init.status!==200)throw usecSafeSendError('init-http-'+init.status);
  const dest=usecSession(init.headers.get('location'));
  for(let offset=0;offset<m.size;offset+=USEC_GOOGLE_CHUNK){
    const length=Math.min(USEC_GOOGLE_CHUNK,m.size-offset),end=offset+length,b=await usecRange(env,ref,m,offset,length);let res;
    try{res=await fetch(dest.href,{method:'PUT',headers:{...auth,'Content-Type':'video/mp4','Content-Length':String(length),'Content-Range':'bytes '+offset+'-'+(end-1)+'/'+m.size},body:b,redirect:'manual',signal:AbortSignal.timeout(Math.min(90000,usecBudget(deadline)))});}catch{}
    if(!res||res.status>=500){
      // Same-session status only; no repeat body, new session, or uncertain acknowledgement.
      try{res=await fetch(dest.href,{method:'PUT',headers:{...auth,'Content-Length':'0','Content-Range':'bytes */'+m.size},body:new Uint8Array(0),redirect:'manual',signal:AbortSignal.timeout(Math.min(30000,usecBudget(deadline)))});}catch{throw usecSafeSendError('probe-network');}
    }
    if(res.headers.has('retry-after'))throw usecSafeSendError('retry-after-'+res.status);
    if(end===m.size){if(![200,201].includes(res.status))throw usecSafeSendError('final-http-'+res.status);return usecResultV31(res,m);}
    if(!usecAck(res,end))throw usecSafeSendError('chunk-http-'+res.status);
  }
  throw usecSafeSendError('missing-final-receipt');
}
async function usecResultV31(res,m){
  if(![200,201].includes(res.status))throw usecSafeSendError('upload-result');
  const v=await res.json();if(!/^[A-Za-z0-9_-]{11}$/.test(v.id||'')||v.snippet?.channelId!==USEC_ID||v.snippet?.title!==m.title||v.snippet?.description!==m.description||v.status?.privacyStatus!=='public'||v.status?.publishAt)throw usecSafeSendError('upload-result');
  return v.id;
}
async function usecReconcile(env,row,auth,uploads){
  const q=(sql,...args)=>usecSQL(env,sql,...args),m=usecManifest(row);let next='',pages=0,matches=[];
  do{
    if(++pages>100)throw Error('inventory-too-large');
    const list=await google('https://www.googleapis.com/youtube/v3/playlistItems?part=snippet,contentDetails&maxResults=50&playlistId='+encodeURIComponent(uploads)+(next?'&pageToken='+encodeURIComponent(next):''),{headers:auth,signal:AbortSignal.timeout(30000)});
    if(!Array.isArray(list.items))throw Error('inventory');
    matches.push(...list.items.filter(x=>x.snippet?.title===m.title));next=list.nextPageToken||'';
  }while(next);
  if(matches.length!==1){
    await q("UPDATE usec_public_release SET note=?,updated=? WHERE slug=? AND status='review'",matches.length?'send ambiguous; duplicate-title review':'send ambiguous; no exact-title inventory receipt; do not retry',Date.now(),m.slug).run();return;
  }
  const vid=matches[0]?.contentDetails?.videoId;
  if(!/^[A-Za-z0-9_-]{11}$/.test(vid||''))throw Error('inventory-id');
  const data=await google('https://www.googleapis.com/youtube/v3/videos?part=snippet,status&id='+encodeURIComponent(vid),{headers:auth});
  const v=data.items?.[0];
  if(data.items?.length!==1||v.id!==vid||v.snippet?.channelId!==USEC_ID||v.snippet?.title!==m.title||v.snippet?.description!==m.description||v.status?.privacyStatus!=='public'||v.status?.publishAt)throw Error('reconcile-metadata');
  const lock=await q("UPDATE usec_public_release SET status='checking',video_id=?,note='recovered existing exact public title and description after ambiguous send',updated=? WHERE slug=? AND status='review'",vid,Date.now(),m.slug).run();
  if(lock.meta.changes===1)await usecCheck(env,auth,m,vid);
}
async function usecAccess(env){
  const g=await readVault(env,USEC_GRANT),c=await readVault(env,'config');
  if(g?.channel!==USEC_ID||!c?.client_id||!c.client_secret)throw Error('grant');
  const t=await google('https://oauth2.googleapis.com/token',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({...c,grant_type:'refresh_token',refresh_token:g.refresh_token})});
  if(typeof t.access_token!=='string'||!SCOPES.every(s=>t.scope?.split(' ').includes(s)))throw Error('scope');
  return {auth:{Authorization:'Bearer '+t.access_token},uploads:await usecIdentity(t.access_token)};
}
function usecResource(m){return {snippet:{title:m.title,description:m.description,tags:m.tags,categoryId:'27',defaultLanguage:'en',defaultAudioLanguage:'en'},status:{privacyStatus:'public',selfDeclaredMadeForKids:false,containsSyntheticMedia:m.altered_or_synthetic_content}};}
async function usecCheck(env,auth,m,vid){
  const q=(sql,...args)=>usecSQL(env,sql,...args);
  const d=await google('https://www.googleapis.com/youtube/v3/videos?part=snippet,status&id='+encodeURIComponent(vid),{headers:auth});
  const v=d.items?.[0];
  if(d.items?.length!==1||!v||v.id!==vid||v.snippet?.channelId!==USEC_ID||v.snippet?.title!==m.title||v.snippet?.description!==m.description||v.status?.privacyStatus!=='public'||v.status?.publishAt){await q("UPDATE usec_public_release SET status='review',note='receipt identity or privacy mismatch',updated=? WHERE slug=? AND status='checking'",Date.now(),m.slug).run();return;}
  if(v.status.uploadStatus==='uploaded')return;
  if(v.status.uploadStatus!=='processed'){await q("UPDATE usec_public_release SET status='review',note='not processed',updated=? WHERE slug=? AND status='checking'",Date.now(),m.slug).run();return;}
  const lock=await q("UPDATE usec_public_release SET status='thumbnail',note='public and processed; thumbnail pending',updated=? WHERE slug=? AND status='checking'",Date.now(),m.slug).run();if(lock.meta.changes!==1)return;
  let note='public and processed';
  if(m.thumbnail_sha256){try{
    const b=await usecRead(env,usecRoot(m)+'thumbnail.jpg',null,2*1024*1024),a=new Uint8Array(b);
    if(a[0]!==255||a[1]!==216||hexOf(await crypto.subtle.digest('SHA-256',b))!==m.thumbnail_sha256)throw Error('thumbnail-hash-format');
    await google('https://www.googleapis.com/upload/youtube/v3/thumbnails/set?uploadType=media&videoId='+encodeURIComponent(vid),{method:'POST',headers:{...auth,'Content-Type':'image/jpeg'},body:b});note+='; thumbnail done';
  }catch{note+='; thumbnail needs review';}}
  await q("UPDATE usec_public_release SET status='public',note=?,updated=? WHERE slug=? AND status='thumbnail'",note,Date.now(),m.slug).run();
}
async function usecOne(env,row,auth,uploads){
  const q=(sql,...args)=>usecSQL(env,sql,...args);let stage='manifest',claimed=false;const deadline=Date.now()+USEC_MAX_RUN_MS;
  try{
    const m=usecManifest(row);
    const qa=await q('SELECT slug FROM usec_public_approvals WHERE slug=? AND manifest=?',row.slug,row.manifest).first();if(!qa)throw Error('qa-gate');
    if(row.status==='checking'){stage='receipt';await usecCheck(env,auth,m,row.video_id);return;}
    stage='inventory';
    // Verify the entire accessible inventory (bounded); reject same-title rather than silently
    // associating a potentially different old video. Known checking receipts bypass inventory.
    let next='',pages=0;
    do{
      if(++pages>100)throw Error('inventory-too-large');
      const remaining=usecBudget(deadline);
      const list=await google('https://www.googleapis.com/youtube/v3/playlistItems?part=snippet,contentDetails&maxResults=50&playlistId='+encodeURIComponent(uploads)+(next?'&pageToken='+encodeURIComponent(next):''),{headers:auth,signal:AbortSignal.timeout(Math.min(30000,remaining))});
      if(!Array.isArray(list.items))throw Error('inventory');
      if(list.items.some(v=>v.snippet?.title===m.title))throw Error('duplicate-review');
      next=list.nextPageToken||'';
    }while(next);
    stage='asset';const lock=await q("UPDATE usec_public_release SET status='sending',note='claimed before upload',updated=? WHERE slug=? AND status='queued'",Date.now(),m.slug).run();if(lock.meta.changes!==1)return;claimed=true;
    const ref=await usecCompose(env,m,deadline);stage='send';
    const vid=await usecSendChunks(env,auth,m,ref,deadline);
    await q("UPDATE usec_public_release SET status='checking',video_id=?,note='uploaded; checking public processing',updated=? WHERE slug=? AND status='sending'",vid,Date.now(),m.slug).run();stage='receipt';await usecCheck(env,auth,m,vid);
  }catch(e){if(stage==='receipt')return;await q("UPDATE usec_public_release SET status='review',note=?,updated=? WHERE slug=? AND status=?",'blocked at '+stage+(stage==='send'&&/^(init-http-\d{3}|final-http-\d{3}|chunk-http-\d{3}|retry-after-\d{3}|range-object-changed|range-size|probe-network|upload-session|upload-result|missing-final-receipt|multipart-hash|multipart-changed)$/.test(e.message)?': '+e.message:''),Date.now(),row.slug,claimed?'sending':'queued').run();}
}
export async function usecTick(env){
  const q=(sql,...args)=>usecSQL(env,sql,...args);
  const rows=await q("SELECT slug,title,status,video_id,manifest FROM usec_public_release WHERE status IN ('queued','checking') AND due<=? ORDER BY CASE WHEN status='checking' THEN 0 ELSE 1 END,due LIMIT 1",Date.now()).all();
  const recovery=await q("SELECT slug,title,status,video_id,manifest FROM usec_public_release WHERE status='review' AND video_id IS NULL AND (note LIKE 'blocked at send%' OR note LIKE 'send ambiguous;%') ORDER BY updated LIMIT 1").all();
  if(!rows.results?.length&&!recovery.results?.length)return;
  if((await readVault(env,USEC_GRANT))?.channel!==USEC_ID)return;
  let access;try{access=await usecAccess(env);}catch{return;}
  for(const row of recovery.results||[]){try{await usecReconcile(env,row,access.auth,access.uploads);}catch{}}
  for(const row of rows.results||[])await usecOne(env,row,access.auth,access.uploads);
}


// EUL public-release route: explicit owner-authorized public QA gate, exact existing EUL grant.
const EULP_PART_SIZE=720*1024;
const EULP_MAX_SIZE=512*1024*1024;
// Eight legacy 720 KiB blobs = 5.625 MiB, above R2 multipart minimum of 5 MiB.
const EULP_UPLOAD_SIZE=8*EULP_PART_SIZE;
const EULP_MAX_RUN_MS=12*60*1000;
const EULP_STALE_MS=20*60*1000;
const eulpSQL=(env,sql,...args)=>env.DB.prepare(sql).bind(...args);
const eulpSHA=s=>typeof s==='string'&&/^[a-f0-9]{64}$/.test(s);
function eulpManifest(row){
  const m=JSON.parse(row.manifest);
  const keys=['slug','channel_id','handle','format','title','description','tags','made_for_kids','altered_or_synthetic_content','privacy','sha256','size','thumbnail_sha256','qa_evidence_sha256'];
  if(!m||typeof m!=='object'||Array.isArray(m)||Object.keys(m).length!==keys.length||keys.some(k=>!Object.hasOwn(m,k))||typeof row.slug!=='string'||row.slug.length<16||row.slug.length>120||!/^\d{4}-\d{2}-\d{2}-(video|short)(?:-[a-z0-9-]+)?$/.test(row.slug))throw Error('manifest-invalid');
  const day=row.slug.slice(0,10),parsed=new Date(day+'T00:00:00Z');
  if(day<'2027-01-01'||!Number.isFinite(parsed.getTime())||parsed.toISOString().slice(0,10)!==day||m.slug!==row.slug||m.title!==row.title||m.channel_id!==EUL_ID||m.handle!==EUL_HANDLE||!['video','short'].includes(m.format)||row.slug.split('-')[3]!==m.format||m.privacy!=='public'||!eulpSHA(m.qa_evidence_sha256)||m.made_for_kids!==false||typeof m.altered_or_synthetic_content!=='boolean'||typeof m.title!=='string'||m.title.trim()!==m.title||m.title.length<6||m.title.length>100||typeof m.description!=='string'||m.description.trim().length<100||m.description.length>5000||!Array.isArray(m.tags)||m.tags.length<1||m.tags.length>50||m.tags.some(t=>typeof t!=='string'||t.trim()!==t||t.length<1||t.length>100)||m.tags.join(',').length>450||new Set(m.tags).size!==m.tags.length||!eulpSHA(m.sha256)||!Number.isSafeInteger(m.size)||m.size<8||m.size>EULP_MAX_SIZE||!eulpSHA(m.thumbnail_sha256))throw Error('manifest-invalid');
  return m;
}
function eulpRoot(m){return 'everything-university-labs/public-stage/'+m.slug+'/';}
async function eulpRead(env,key,size,max){
  const obj=await env.MEDIA.get(key);
  if(!obj||!Number.isSafeInteger(obj.size)||obj.size<1||obj.size>max||(size!==null&&obj.size!==size))throw Error('media-size');
  const bytes=await obj.arrayBuffer();
  if(bytes.byteLength!==obj.size)throw Error('media-size');
  return bytes;
}
function eulpBudget(deadline){const remaining=deadline-Date.now();if(remaining<1000)throw Error('time-budget');return remaining;}
async function eulpChunk(env,m,offset,deadline){
  if(!Number.isInteger(offset)||offset<0||offset>=m.size||offset%EULP_UPLOAD_SIZE!==0)throw Error('chunk-offset');
  const out=new Uint8Array(Math.min(EULP_UPLOAD_SIZE,m.size-offset)),root=eulpRoot(m);
  // A single 5.625 MiB chunk is the largest explicit media allocation; reads are sequential to limit shared connection/memory contention.
  for(let pos=0;pos<out.length;){
    eulpBudget(deadline);
    const promises=[];
    for(let n=0;n<1&&pos<out.length;n++){
      const idx=(offset+pos)/EULP_PART_SIZE,len=Math.min(EULP_PART_SIZE,out.length-pos),at=pos;
      promises.push(eulpRead(env,root+'part-'+String(idx).padStart(3,'0')+'.bin',len,EULP_PART_SIZE).then(bytes=>out.set(new Uint8Array(bytes),at)));
      pos+=len;
    }
    await Promise.all(promises);
  }
  return out;
}
async function eulpCompose(env,m,deadline){
  if(typeof crypto.DigestStream!=='function')throw Error('streaming-sha-unavailable');
  // Private, unique, EUL public-approved key; no public URL, no overwrites, no other channel storage.
  const key='everything-university-labs/public-verified/'+m.slug+'-'+m.sha256.slice(0,16)+'-'+crypto.randomUUID()+'.mp4';
  const upload=await env.MEDIA.createMultipartUpload(key,{httpMetadata:{contentType:'video/mp4'},customMetadata:{sha256:m.sha256,slug:m.slug,channel:EUL_ID}});
  const stream=new crypto.DigestStream('SHA-256'),writer=stream.getWriter(),parts=[],digest=stream.digest;
  digest.catch(()=>{});
  let complete=false;
  try{
    for(let pos=0,i=1;pos<m.size;pos+=EULP_UPLOAD_SIZE,i++){
      eulpBudget(deadline);
      const bytes=await eulpChunk(env,m,pos,deadline);
      if(!pos&&new TextDecoder().decode(bytes.subarray(4,8))!=='ftyp')throw Error('media-format');
      await writer.write(bytes);
      const part=await upload.uploadPart(i,bytes);
      if(part.partNumber!==i||typeof part.etag!=='string'||!part.etag)throw Error('multipart-part');
      parts.push(part);
    }
    await writer.close();
    if(hexOf(await digest)!==m.sha256)throw Error('media-hash');
    const obj=await upload.complete(parts);
    complete=true;
    if(obj.key!==key||obj.size!==m.size||!obj.etag||!obj.version)throw Error('multipart-result');
    return {key,size:obj.size,etag:obj.etag,version:obj.version};
  }catch(e){try{await writer.abort();}catch{}if(!complete){try{await upload.abort();}catch{}}throw e;}
}
async function eulpObject(env,ref,m){
  const obj=await env.MEDIA.get(ref.key,{onlyIf:{etagMatches:ref.etag}});
  if(!obj?.body||obj.size!==m.size||obj.etag!==ref.etag||obj.version!==ref.version||obj.customMetadata?.sha256!==m.sha256||obj.customMetadata?.slug!==m.slug||obj.customMetadata?.channel!==EUL_ID){try{await obj?.body?.cancel();}catch{}throw Error('multipart-changed');}
  return obj;
}
async function eulpVerifyObject(env,ref,m,deadline){
  // Independently read back the completed, precise object version and hash its full content.
  // No buffer: the R2 stream pipes directly through native streaming SHA-256.
  const obj=await eulpObject(env,ref,m),stream=new crypto.DigestStream('SHA-256'),digest=stream.digest;
  digest.catch(()=>{});
  await obj.body.pipeTo(stream,{signal:AbortSignal.timeout(eulpBudget(deadline))});
  if(hexOf(await digest)!==m.sha256)throw Error('multipart-hash');
}
function eulpSession(location){
  let u;try{u=new URL(location);}catch{throw Error('upload-session');}
  // Never follow redirects or send a token to a different host/path.
  if(u.origin!=='https://www.googleapis.com'||u.username||u.password||u.hash||u.pathname!=='/upload/youtube/v3/videos'||u.searchParams.get('uploadType')!=='resumable'||u.searchParams.getAll('upload_id').length!==1||!u.searchParams.get('upload_id'))throw Error('upload-session');
  return u;
}
// V3.1: fixed 4MiB resumable requests, each actual body is bounded and known-length.
// Reconciliation never uploads data, requeues or opens a new Google session.
const EULP_GOOGLE_CHUNK=4*1024*1024;
function eulpSafeSendError(code){return Error(code);}
async function eulpRange(env,ref,m,offset,length){
  const obj=await env.MEDIA.get(ref.key,{onlyIf:{etagMatches:ref.etag},range:{offset,length}});
  if(!obj?.body||obj.size!==m.size||obj.etag!==ref.etag||obj.version!==ref.version||obj.customMetadata?.sha256!==m.sha256||obj.customMetadata?.slug!==m.slug||obj.customMetadata?.channel!==EUL_ID)throw eulpSafeSendError('range-object-changed');
  const b=await obj.arrayBuffer();if(b.byteLength!==length)throw eulpSafeSendError('range-size');return b;
}
function eulpAck(res,end){return res.status===308&&res.headers.get('range')==='bytes=0-'+(end-1);}
async function eulpSendChunks(env,auth,m,ref,deadline){
  await eulpVerifyObject(env,ref,m,deadline);
  const init=await fetch('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',{method:'POST',headers:{...auth,'Content-Type':'application/json','X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':String(m.size)},body:JSON.stringify(eulpResource(m)),redirect:'manual',signal:AbortSignal.timeout(Math.min(30000,eulpBudget(deadline)))});
  if(init.status!==200)throw eulpSafeSendError('init-http-'+init.status);
  const dest=eulpSession(init.headers.get('location'));
  for(let offset=0;offset<m.size;offset+=EULP_GOOGLE_CHUNK){
    const length=Math.min(EULP_GOOGLE_CHUNK,m.size-offset),end=offset+length,b=await eulpRange(env,ref,m,offset,length);let res;
    try{res=await fetch(dest.href,{method:'PUT',headers:{...auth,'Content-Type':'video/mp4','Content-Length':String(length),'Content-Range':'bytes '+offset+'-'+(end-1)+'/'+m.size},body:b,redirect:'manual',signal:AbortSignal.timeout(Math.min(90000,eulpBudget(deadline)))});}catch{}
    if(!res||res.status>=500){
      // Same-session status only; no repeat body, new session, or uncertain acknowledgement.
      try{res=await fetch(dest.href,{method:'PUT',headers:{...auth,'Content-Length':'0','Content-Range':'bytes */'+m.size},body:new Uint8Array(0),redirect:'manual',signal:AbortSignal.timeout(Math.min(30000,eulpBudget(deadline)))});}catch{throw eulpSafeSendError('probe-network');}
    }
    if(res.headers.has('retry-after'))throw eulpSafeSendError('retry-after-'+res.status);
    if(end===m.size){if(![200,201].includes(res.status))throw eulpSafeSendError('final-http-'+res.status);return eulpResultV31(res,m);}
    if(!eulpAck(res,end))throw eulpSafeSendError('chunk-http-'+res.status);
  }
  throw eulpSafeSendError('missing-final-receipt');
}
// A known video ID is retained only after matching exact EUL identity, exact title and description.
// A valid but nonpublic result is never retried or silently counted as a public receipt.
function eulpKnown(v,m){
  return /^[A-Za-z0-9_-]{11}$/.test(v?.id||'')&&v.snippet?.channelId===EUL_ID&&v.snippet?.title===m.title&&v.snippet?.description===m.description;
}
function eulpDisclosure(v,m){
  const s=v?.status;
  if(!s||s.privacyStatus!=='public'||s.publishAt)return false;
  if(Object.hasOwn(s,'selfDeclaredMadeForKids')&&s.selfDeclaredMadeForKids!==false)return false;
  if(Object.hasOwn(s,'madeForKids')&&s.madeForKids!==false)return false;
  if(Object.hasOwn(s,'containsSyntheticMedia')&&s.containsSyntheticMedia!==m.altered_or_synthetic_content)return false;
  return true;
}
function eulpFullMetadata(v,m){
  const s=v?.snippet;
  if(!s||!eulpDisclosure(v,m)||s.categoryId!=='27'||s.defaultLanguage&&s.defaultLanguage!=='en'||s.defaultAudioLanguage&&s.defaultAudioLanguage!=='en')return false;
  if(!Array.isArray(s.tags)||s.tags.some(t=>typeof t!=='string')||JSON.stringify([...s.tags].sort())!==JSON.stringify([...m.tags].sort()))return false;
  // A positive disclosure may not be silently dropped. False fields can be omitted by Google.
  if(m.altered_or_synthetic_content&&v.status?.containsSyntheticMedia!==true)return false;
  return true;
}
async function eulpResultV31(res,m){
  if(![200,201].includes(res.status))throw eulpSafeSendError('upload-result');
  const v=await res.json();
  if(!eulpKnown(v,m))throw eulpSafeSendError('upload-result');
  return {vid:v.id,publicRequestedConfirmed:eulpDisclosure(v,m)};
}
function eulpResource(m){return {snippet:{title:m.title,description:m.description,tags:m.tags,categoryId:'27',defaultLanguage:'en',defaultAudioLanguage:'en'},status:{privacyStatus:'public',selfDeclaredMadeForKids:false,containsSyntheticMedia:m.altered_or_synthetic_content}};}
function eulpTitleKey(s){return typeof s==='string'?s.normalize('NFKC').trim().toLowerCase():'';}
async function eulpInventory(env,auth,uploads,m,deadline){
  let next='',pages=0,matches=[];
  const seen=new Set();
  do{
    if(++pages>100||seen.has(next))throw Error('inventory-too-large-or-loop');
    seen.add(next);
    const list=await google('https://www.googleapis.com/youtube/v3/playlistItems?part=snippet,contentDetails&maxResults=50&playlistId='+encodeURIComponent(uploads)+(next?'&pageToken='+encodeURIComponent(next):''),{headers:auth,signal:AbortSignal.timeout(Math.min(30000,eulpBudget(deadline)))});
    if(!Array.isArray(list.items)||list.nextPageToken&&typeof list.nextPageToken!=='string')throw Error('inventory');
    matches.push(...list.items.filter(x=>eulpTitleKey(x.snippet?.title)===eulpTitleKey(m.title)));
    next=list.nextPageToken||'';
  }while(next);
  return matches;
}
async function eulpQA(env,row){
  const qa=await eulpSQL(env,'SELECT slug FROM eul_public_approvals WHERE slug=? AND manifest=?',row.slug,row.manifest).first();
  if(!qa)throw Error('qa-gate');
}
async function eulpReconcile(env,row,auth,uploads){
  const q=(sql,...args)=>eulpSQL(env,sql,...args),m=eulpManifest(row);
  if(row.status!=='review'||row.video_id!==null)throw Error('reconcile-state');
  await eulpQA(env,row);
  const matches=await eulpInventory(env,auth,uploads,m,Date.now()+EULP_MAX_RUN_MS);
  if(matches.length!==1){
    await q("UPDATE eul_public_release SET note=?,updated=? WHERE slug=? AND status='review' AND video_id IS NULL",matches.length?'send ambiguous; duplicate-title review':'send ambiguous; no exact-title inventory receipt; do not retry',Date.now(),m.slug).run();return;
  }
  const vid=matches[0]?.contentDetails?.videoId;
  if(!/^[A-Za-z0-9_-]{11}$/.test(vid||''))throw Error('inventory-id');
  const data=await google('https://www.googleapis.com/youtube/v3/videos?part=snippet,status&id='+encodeURIComponent(vid),{headers:auth});
  const v=data.items?.[0];
  if(data.items?.length!==1||v.id!==vid||!eulpKnown(v,m)){
    await q("UPDATE eul_public_release SET note='send ambiguous; inventory metadata mismatch; no retry',updated=? WHERE slug=? AND status='review' AND video_id IS NULL",Date.now(),m.slug).run();return;
  }
  if(!eulpDisclosure(v,m)){
    await q("UPDATE eul_public_release SET video_id=?,note='recovered exact existing nonpublic or disclosure-mismatched upload; HOLD no retry',updated=? WHERE slug=? AND status='review' AND video_id IS NULL",vid,Date.now(),m.slug).run();return;
  }
  const lock=await q("UPDATE eul_public_release SET status='checking',video_id=?,note='recovered existing exact public title and description after ambiguous send',updated=? WHERE slug=? AND status='review' AND video_id IS NULL",vid,Date.now(),m.slug).run();
  if(lock.meta.changes===1)await eulpCheck(env,auth,m,vid,'checking');
}
async function eulpThumbnail(env,m){
  const b=await eulpRead(env,eulpRoot(m)+'thumbnail.jpg',null,2*1024*1024),a=new Uint8Array(b);
  if(a[0]!==255||a[1]!==216||a[a.length-2]!==255||a[a.length-1]!==217||hexOf(await crypto.subtle.digest('SHA-256',b))!==m.thumbnail_sha256)throw Error('thumbnail-hash-format');
  return b;
}
async function eulpCheck(env,auth,m,vid,from){
  if(!['checking','thumbnail'].includes(from)||!/^[A-Za-z0-9_-]{11}$/.test(vid||''))throw Error('receipt-state');
  const q=(sql,...args)=>eulpSQL(env,sql,...args);
  const d=await google('https://www.googleapis.com/youtube/v3/videos?part=snippet,status,processingDetails&id='+encodeURIComponent(vid),{headers:auth});
  const v=d.items?.[0];
  if(d.items?.length!==1||v.id!==vid||!eulpKnown(v,m)||!eulpDisclosure(v,m)){
    await q("UPDATE eul_public_release SET status='review',note='receipt identity, privacy or disclosure mismatch; HOLD no retry',updated=? WHERE slug=? AND status=? AND video_id=?",Date.now(),m.slug,from,vid).run();return;
  }
  if(v.status.uploadStatus==='uploaded'||v.status.uploadStatus==='processed'&&v.processingDetails?.processingStatus==='processing')return;
  if(v.status.uploadStatus!=='processed'||!eulpFullMetadata(v,m)||v.processingDetails?.processingStatus&&v.processingDetails.processingStatus!=='succeeded'){
    await q("UPDATE eul_public_release SET status='review',note='not processed or required metadata mismatched; HOLD no retry',updated=? WHERE slug=? AND status=? AND video_id=?",Date.now(),m.slug,from,vid).run();return;
  }
  if(from==='thumbnail'){
    // An interrupted thumbnail send is not retried. Verify public/processed again and record caveat.
    await q("UPDATE eul_public_release SET status='public',note='public and processed; interrupted thumbnail review, not retried',updated=? WHERE slug=? AND status='thumbnail' AND video_id=?",Date.now(),m.slug,vid).run();return;
  }
  const lock=await q("UPDATE eul_public_release SET status='thumbnail',note='public and processed; thumbnail pending',updated=? WHERE slug=? AND status='checking' AND video_id=?",Date.now(),m.slug,vid).run();if(lock.meta.changes!==1)return;
  let note='public and processed';
  try{
    const b=await eulpThumbnail(env,m);
    await google('https://www.googleapis.com/upload/youtube/v3/thumbnails/set?uploadType=media&videoId='+encodeURIComponent(vid),{method:'POST',headers:{...auth,'Content-Type':'image/jpeg'},body:b});note+='; thumbnail done';
  }catch{note+='; thumbnail needs review';}
  await q("UPDATE eul_public_release SET status='public',note=?,updated=? WHERE slug=? AND status='thumbnail' AND video_id=?",note,Date.now(),m.slug,vid).run();
}
async function eulpOne(env,row,auth,uploads){
  const q=(sql,...args)=>eulpSQL(env,sql,...args);let stage='manifest',claimed=false;const deadline=Date.now()+EULP_MAX_RUN_MS;
  try{
    const m=eulpManifest(row);
    await eulpQA(env,row);
    if(['checking','thumbnail'].includes(row.status)){stage='receipt';await eulpCheck(env,auth,m,row.video_id,row.status);return;}
    if(row.status!=='queued'||row.video_id!==null)throw Error('queue-state');
    stage='inventory';
    if((await eulpInventory(env,auth,uploads,m,deadline)).length)throw Error('duplicate-review');
    stage='asset';const lock=await q("UPDATE eul_public_release SET status='sending',note='claimed before upload',updated=? WHERE slug=? AND status='queued' AND video_id IS NULL",Date.now(),m.slug).run();if(lock.meta.changes!==1)return;
    claimed=true;
    // Check that the exact approved thumbnail exists BEFORE spending an upload quota.
    await eulpThumbnail(env,m);
    const ref=await eulpCompose(env,m,deadline);stage='send';
    const result=await eulpSendChunks(env,auth,m,ref,deadline);
    if(!result.publicRequestedConfirmed){
      await q("UPDATE eul_public_release SET status='review',video_id=?,note='Google returned exact existing upload but privacy or disclosure not public as requested; HOLD no retry',updated=? WHERE slug=? AND status='sending' AND video_id IS NULL",result.vid,Date.now(),m.slug).run();return;
    }
    const ack=await q("UPDATE eul_public_release SET status='checking',video_id=?,note='uploaded; checking public processing',updated=? WHERE slug=? AND status='sending' AND video_id IS NULL",result.vid,Date.now(),m.slug).run();if(ack.meta.changes!==1)return;
    stage='receipt';await eulpCheck(env,auth,m,result.vid,'checking');
  }catch(e){
    if(stage==='receipt')return;
    const allowed=/^(init-http-\d{3}|final-http-\d{3}|chunk-http-\d{3}|retry-after-\d{3}|range-object-changed|range-size|probe-network|upload-session|upload-result|missing-final-receipt|multipart-hash|multipart-changed)$/;
    await q("UPDATE eul_public_release SET status='review',note=?,updated=? WHERE slug=? AND status=? AND video_id IS NULL",'blocked at '+stage+(stage==='send'&&allowed.test(e.message)?': '+e.message:''),Date.now(),row.slug,claimed?'sending':'queued').run();
  }
}
export async function eulpTick(env){
  const q=(sql,...args)=>eulpSQL(env,sql,...args);
  const now=Date.now(),productionDate=new Date(now+7*60*60*1000).toISOString().slice(0,10);
  // A missed production date never becomes a second pair on another day. Existing sends may still be verified.
  await q("UPDATE eul_public_release SET status='review',note='missed scheduled Bangkok production date; HOLD no catch-up upload',updated=? WHERE status='queued' AND video_id IS NULL AND substr(slug,1,10)<? AND due<=?",now,productionDate,now).run();
  // An interrupted uploader can never be retried, only reconciled read-only after its run budget.
  await q("UPDATE eul_public_release SET status='review',note='send ambiguous; stale sending; reconcile only; no retry',updated=? WHERE status='sending' AND video_id IS NULL AND updated<?",Date.now(),Date.now()-EULP_STALE_MS).run();
  const rows=await q("SELECT slug,title,status,video_id,manifest FROM eul_public_release WHERE (status IN ('queued','checking') OR (status='thumbnail' AND updated<?)) AND due<=? ORDER BY CASE WHEN status='queued' THEN 1 ELSE 0 END,due LIMIT 1",Date.now()-EULP_STALE_MS,Date.now()).all();
  const recovery=await q("SELECT slug,title,status,video_id,manifest FROM eul_public_release WHERE status='review' AND video_id IS NULL AND (note LIKE 'blocked at send%' OR note LIKE 'send ambiguous;%') ORDER BY updated LIMIT 1").all();
  if(!rows.results?.length&&!recovery.results?.length)return;
  // This calls the original dedicated EUL vault/refresh/channel identity checker. Never use another grant.
  let access;try{access=await eulAccess(env);}catch{
    for(const row of rows.results||[]){
      await q("UPDATE eul_public_release SET status='review',note='blocked grant or pinned channel identity; HOLD, no send or retry',updated=? WHERE slug=? AND status=? AND video_id IS ?",Date.now(),row.slug,row.status,row.video_id).run();
    }
    for(const row of recovery.results||[]){
      await q("UPDATE eul_public_release SET note='blocked grant or pinned channel identity; ambiguous receipt review only, HOLD no retry',updated=? WHERE slug=? AND status='review' AND video_id IS NULL",Date.now(),row.slug).run();
    }
    return;
  }
  for(const row of recovery.results||[]){try{await eulpReconcile(env,row,access.auth,access.uploads);}catch{}}
  for(const row of rows.results||[])await eulpOne(env,row,access.auth,access.uploads);
}


// Academy of Kingdoms: isolated enrollment with the existing Google client.
// Channel ID and handle must be pinned after the owner-authorized Studio rename.
const AOK_ID='UCL9B8oYoXD0oexOtr83SWHA';
const AOK_HANDLE='@academyofkingdoms';
const AOK_TITLE='Academy of Kingdoms';
const AOK_ORIGIN='https://acne-youtube-automation.ramatladi-mphela.workers.dev';
const AOK_GRANT='academy_of_kingdoms_youtube';
async function aokIdentity(token){
  const d=await google('https://www.googleapis.com/youtube/v3/channels?part=id,snippet,contentDetails&mine=true',{headers:{Authorization:'Bearer '+token}});
  const ch=d.items?.[0];
  if(d.items?.length!==1||d.nextPageToken||ch?.id!==AOK_ID||ch.snippet?.customUrl?.toLowerCase()!==AOK_HANDLE.toLowerCase()||ch.snippet?.title!==AOK_TITLE||!ch.contentDetails?.relatedPlaylists?.uploads)throw new SafeError('Google did not authorize exactly '+AOK_TITLE+'. No grant saved.',403);
  return ch.contentDetails.relatedPlaylists.uploads;
}
function aokPage(connected){
  return new Response('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+AOK_TITLE+' | YouTube</title><style>body{font:17px system-ui;max-width:38rem;margin:12vh auto;padding:24px;color:#14354b}button{background:#164166;color:white;font:bold 16px system-ui;border:0;border-radius:8px;padding:16px 22px}</style><h1>'+AOK_TITLE+' YouTube</h1><p>'+(connected?'Connected. Cloud publishing is enabled.':'Connect only '+AOK_HANDLE+' to the existing Google publishing app. Select the corresponding brand account when Google prompts for a channel.')+'</p>'+(connected?'':'<form action="/academy-of-kingdoms/connect" method="get"><button>Continue with Google</button></form>')+'<p><a href="https://www.youtube.com/channel/'+AOK_ID+'">View channel</a></p></html>',{headers:{...headers,'Content-Type':'text/html;charset=utf-8','X-Robots-Tag':'noindex','Content-Security-Policy':"default-src 'none'; style-src 'unsafe-inline'; form-action 'self' https://accounts.google.com; base-uri 'none'; frame-ancestors 'none'"}});
}
export async function aokConnect(r,env,u){
  if(!/^UC[A-Za-z0-9_-]{22}$/.test(AOK_ID)||!/^@[A-Za-z0-9_.-]{3,30}$/.test(AOK_HANDLE))throw new SafeError('Academy channel identity has not been configured',503);
  if(u.origin!==AOK_ORIGIN)throw new SafeError('Wrong host',403);
  if(r.method!=='GET')throw new SafeError('Method rejected',405);
  const connected=await readVault(env,AOK_GRANT);
  if(u.pathname==='/academy-of-kingdoms')return aokPage(connected?.channel===AOK_ID);
  if(connected?.channel===AOK_ID)return new Response(null,{status:303,headers:{...headers,Location:'/academy-of-kingdoms'}});
  const c=await readVault(env,'config');
  if(!c?.client_id||!c.client_secret)throw new SafeError('Web client unavailable',503);
  if(u.pathname==='/academy-of-kingdoms/connect'){
    const state='aok.'+random(),verifier=random();
    const value=await seal(env,{state,verifier,expires:Date.now()+600000});
    const p=new URLSearchParams({client_id:c.client_id,redirect_uri:AOK_ORIGIN+'/oauth/callback',response_type:'code',scope:SCOPES.join(' '),state,code_challenge:await hash(verifier),code_challenge_method:'S256',access_type:'offline',prompt:'select_account consent'});
    return new Response(null,{status:303,headers:{...headers,'Set-Cookie':cookie('__Host-aok',value,600),Location:'https://accounts.google.com/o/oauth2/v2/auth?'+p}});
  }
  if(u.pathname!=='/oauth/callback')throw new SafeError('Invalid request',400);
  const enc=getCookie(r,'__Host-aok');
  if(!enc)throw new SafeError('Start again at /academy-of-kingdoms in the same browser.');
  const grant=await unseal(env,enc);
  const code=u.searchParams.get('code');
  if(grant.expires<Date.now()||grant.state!==u.searchParams.get('state')||!grant.verifier||!code)throw new SafeError('Consent expired or cancelled. Restart at /academy-of-kingdoms.');
  const t=await google('https://oauth2.googleapis.com/token',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({...c,grant_type:'authorization_code',code,code_verifier:grant.verifier,redirect_uri:AOK_ORIGIN+'/oauth/callback'})});
  if(typeof t.refresh_token!=='string'||typeof t.access_token!=='string'||!SCOPES.every(s=>t.scope?.split(' ').includes(s)))throw new SafeError('Offline read and upload permissions required. Restart at /academy-of-kingdoms.');
  await aokIdentity(t.access_token);
  await env.DB.prepare('INSERT OR IGNORE INTO vault(name,value) VALUES(?,?)').bind(AOK_GRANT,await seal(env,{channel:AOK_ID,refresh_token:t.refresh_token})).run();
  return new Response(null,{status:303,headers:{...headers,Location:'/academy-of-kingdoms','Set-Cookie':cookie('__Host-aok','',0)}});
}

// Trusted queue rows are inserted by authorized cloud administrators only.
// No public queue endpoint, no exposed access or refresh tokens.
const AOK_PART_SIZE=8*1024*1024;
const aokSQL=(env,sql,...args)=>env.DB.prepare(sql).bind(...args);
function aokManifest(row){
  const m=JSON.parse(row.manifest);
  const sha=s=>typeof s==='string'&&/^[a-f0-9]{64}$/.test(s);
  if(!/^aok-\d{4}-\d{2}-\d{2}-video-[a-z0-9-]{1,50}$/.test(row.slug)||m.slug!==row.slug||m.title!==row.title||
    m.channel_id!==AOK_ID||m.handle!==AOK_HANDLE||m.format!=='video'||!row.slug.includes('-'+m.format+'-')||typeof m.title!=='string'||m.title.length<6||m.title.length>100||
    typeof m.description!=='string'||m.description.length<100||m.description.length>5000||!Array.isArray(m.tags)||m.tags.some(x=>typeof x!=='string'||x.length>100)||m.tags.join(',').length>450||
    m.made_for_kids!==false||typeof m.altered_or_synthetic_content!=='boolean'||!sha(m.sha256)||!sha(m.index_sha256)||!sha(m.thumbnail_sha256)||!/^([0-9a-f]{40})$/.test(m.media_commit)||!Number.isSafeInteger(m.size)||m.size<8||m.size>512*1024*1024)throw Error('manifest-invalid');
  return m;
}
async function aokMedia(root,name,digest,max,type){
  if(!/^(index\.json|thumbnail\.jpg|part-\d{3}\.bin)$/.test(name))throw Error('asset-name');
  const r=await fetch(root+name,{redirect:'manual',signal:AbortSignal.timeout(90000)});
  if(!r.ok)throw Error('asset-http-'+r.status);
  const value=r.headers.get('content-length'),len=value===null?null:Number(value);
  if(len!==null&&(!Number.isSafeInteger(len)||len<1||len>max)){await r.body?.cancel();throw Error('asset-size');}
  const reader=r.body?.getReader();if(!reader)throw Error('asset-body');
  let pos=0,parts=[],out=len===null?null:new Uint8Array(len);
  for(;;){const {done,value}=await reader.read();if(done)break;if(pos+value.length>max||(out&&pos+value.length>out.length)){await reader.cancel();throw Error('asset-size');}if(out)out.set(value,pos);else parts.push(value);pos+=value.length;}
  if(pos<1||(len!==null&&pos!==len))throw Error('asset-size');
  if(!out){out=new Uint8Array(pos);let i=0;for(const p of parts){out.set(p,i);i+=p.length;}}
  if(hexOf(await crypto.subtle.digest('SHA-256',out))!==digest)throw Error('asset-hash');
  if(type==='video'&&(out.length<8||new TextDecoder().decode(out.subarray(4,8))!=='ftyp'))throw Error('asset-format');
  if(type==='thumbnail'&&(out.length<1000||out[0]!==255||out[1]!==216))throw Error('asset-format');
  return out.buffer;
}
function aokRoot(m){return 'https://raw.githubusercontent.com/ramatladi/videosyndication/'+m.media_commit+'/academy-of-kingdoms/'+m.slug.slice(4,14)+'/worker/'+m.slug+'/';}
async function aokAssemble(env,m){
  const root=aokRoot(m);
  const bytes=await aokMedia(root,'index.json',m.index_sha256,128*1024,'index');
  const idx=JSON.parse(new TextDecoder().decode(bytes));
  if(idx.channel_id!==AOK_ID||idx.slug!==m.slug||idx.sha256!==m.sha256||idx.size!==m.size||!Array.isArray(idx.parts)||idx.parts.length!==Math.ceil(idx.size/AOK_PART_SIZE))throw Error('index-invalid');
  let total=0;
  for(let i=0;i<idx.parts.length;i++){
    const p=idx.parts[i],expected=Math.min(AOK_PART_SIZE,idx.size-total);
    if(p.name!=='part-'+String(i).padStart(3,'0')+'.bin'||p.size!==expected||!/^[a-f0-9]{64}$/.test(p.sha256))throw Error('index-part');total+=p.size;
  }
  if(total!==m.size)throw Error('index-size');
  const key='academy-of-kingdoms/verified/'+m.slug+'-'+m.index_sha256.slice(0,16)+'.mp4';
  const upload=await env.MEDIA.createMultipartUpload(key,{httpMetadata:{contentType:'video/mp4'}});
  try{const parts=[];for(let i=0;i<idx.parts.length;i++){const p=idx.parts[i];const b=await aokMedia(root,p.name,p.sha256,p.size,i===0?'video':'part');if(b.byteLength!==p.size)throw Error('part-size');parts.push(await upload.uploadPart(i+1,b));}const result=await upload.complete(parts);if(result.size!==m.size)throw Error('r2-size');}catch(e){try{await upload.abort();}catch{}throw e;}
  const obj=await env.MEDIA.get(key);if(obj?.size!==m.size||!obj.body)throw Error('r2-read');return obj;
}
async function aokAccess(env){
  const g=await readVault(env,AOK_GRANT),c=await readVault(env,'config');
  if(g?.channel!==AOK_ID||!c?.client_id||!c?.client_secret)throw Error('grant');
  const t=await google('https://oauth2.googleapis.com/token',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({...c,grant_type:'refresh_token',refresh_token:g.refresh_token})});
  if(typeof t.access_token!=='string'||!SCOPES.every(s=>t.scope?.split(' ').includes(s)))throw Error('scope');
  return {auth:{Authorization:'Bearer '+t.access_token},uploads:await aokIdentity(t.access_token)};
}
async function aokCheck(env,auth,m,vid){
  const q=(sql,...args)=>aokSQL(env,sql,...args);
  const out=await google('https://www.googleapis.com/youtube/v3/videos?part=snippet,status&id='+encodeURIComponent(vid),{headers:auth});
  const v=out.items?.[0];if(!v||v.id!==vid||v.snippet?.channelId!==AOK_ID||v.snippet?.title!==m.title)throw Error('receipt-identity');
  if(v.status?.uploadStatus==='uploaded'&&v.status?.privacyStatus==='public')return;
  if(v.status?.uploadStatus!=='processed'||v.status?.privacyStatus!=='public'){await q("UPDATE academy_release SET status='review',note='video not public and processed',updated=? WHERE slug=? AND status='checking'",Date.now(),m.slug).run();return;}
  const mark=await q("UPDATE academy_release SET status='thumbnail',note='public and processed; thumbnail pending',updated=? WHERE slug=? AND status='checking'",Date.now(),m.slug).run();if(mark.meta.changes!==1)return;
  let note='public and processed; thumbnail done';
  try{const img=await aokMedia(aokRoot(m),'thumbnail.jpg',m.thumbnail_sha256,2*1024*1024,'thumbnail');await google('https://www.googleapis.com/upload/youtube/v3/thumbnails/set?uploadType=media&videoId='+encodeURIComponent(vid),{method:'POST',headers:{...auth,'Content-Type':'image/jpeg'},body:img});}catch{note='public and processed; thumbnail needs review';}
  await q("UPDATE academy_release SET status='public',note=?,updated=? WHERE slug=? AND status='thumbnail'",note,Date.now(),m.slug).run();
}
export async function aokTick(env){
  const q=(sql,...args)=>aokSQL(env,sql,...args);
  const row=await q("SELECT slug,title,status,video_id,manifest FROM academy_release WHERE status IN ('queued','checking') AND due<=? ORDER BY CASE WHEN status='checking' THEN 0 ELSE 1 END,due LIMIT 1",Date.now()).first();
  if(!row)return;
  let stage='manifest',claimed=false;
  try{
    const m=aokManifest(row);const approved=await q('SELECT manifest,review_sha256 FROM academy_approvals WHERE slug=?',row.slug).first();if(approved?.manifest!==row.manifest||!(/^[a-f0-9]{64}$/).test(approved?.review_sha256||''))throw Error('approval');stage='grant';
    const {auth,uploads}=await aokAccess(env);
    if(row.status==='checking'){stage='receipt';await aokCheck(env,auth,m,row.video_id);return;}
    stage='inventory';
    // Search the recent upload list; unique slugs/titles also enforced in the trusted D1 queue.
    const list=await google('https://www.googleapis.com/youtube/v3/playlistItems?part=snippet,contentDetails&maxResults=50&playlistId='+encodeURIComponent(uploads),{headers:auth});
    if(!Array.isArray(list.items))throw Error('inventory');
    const matches=list.items.filter(x=>x.snippet?.title===m.title);
    if(matches.length){const vid=matches[0]?.contentDetails?.videoId;if(matches.length!==1||!/^[A-Za-z0-9_-]{11}$/.test(vid||''))throw Error('duplicate-review');const a=await q("UPDATE academy_release SET status='checking',video_id=?,note='existing exact title; adopted',updated=? WHERE slug=? AND status='queued'",vid,Date.now(),m.slug).run();if(a.meta.changes===1){stage='receipt';await aokCheck(env,auth,m,vid);}return;}
    stage='asset';
    const claim=await q("UPDATE academy_release SET status='sending',note='assembling verified media',updated=? WHERE slug=? AND status='queued'",Date.now(),m.slug).run();if(claim.meta.changes!==1)return;claimed=true;
    const obj=await aokAssemble(env,m);stage='send';
    const resource={snippet:{title:m.title,description:m.description,tags:m.tags,categoryId:'27',defaultLanguage:'en',defaultAudioLanguage:'en'},status:{privacyStatus:'public',selfDeclaredMadeForKids:false,containsSyntheticMedia:m.altered_or_synthetic_content}};
    const init=await fetch('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',{method:'POST',headers:{...auth,'Content-Type':'application/json','X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':String(obj.size)},body:JSON.stringify(resource),redirect:'manual',signal:AbortSignal.timeout(30000)});
    const dest=new URL(init.headers.get('location')||'https://invalid');if(!init.ok||dest.origin!=='https://www.googleapis.com')throw Error('upload-init');
    const result=await google(dest.href,{method:'PUT',headers:{...auth,'Content-Type':'video/mp4','Content-Length':String(obj.size)},body:obj.body,signal:AbortSignal.timeout(180000)});
    const vid=result.id;if(!/^[A-Za-z0-9_-]{11}$/.test(vid||'')||(result.snippet?.channelId&&result.snippet.channelId!==AOK_ID))throw Error('upload-result');
    await q("UPDATE academy_release SET status='checking',video_id=?,note='uploaded; processing check pending',updated=? WHERE slug=? AND status='sending'",vid,Date.now(),m.slug).run();stage='receipt';await aokCheck(env,auth,m,vid);
  }catch(e){if(stage==='receipt')return;const detail=stage==='asset'&&/^(asset-(name|http-[1-5][0-9]{2}|size|body|hash|format)|index-(invalid|part|size)|part-size|r2-(size|read))$/.test(e?.message||'')?': '+e.message:'';await q("UPDATE academy_release SET status='review',note=?,updated=? WHERE slug=? AND status=?",'blocked at '+stage+detail,Date.now(),row.slug,claimed?'sending':'queued').run();}
}

// We Are All Animals: isolated enrollment with the existing Google client.
// Channel ID and handle must be pinned after the owner-authorized Studio rename.
const WAA_ID='UC2HMpfKpxwerdzoHlSogi5g';
const WAA_HANDLE='@weareallanimalsTV';
const WAA_TITLE='We Are All Animals';
const WAA_ORIGIN='https://acne-youtube-automation.ramatladi-mphela.workers.dev';
const WAA_GRANT='we_are_all_animals_youtube';
async function waaIdentity(token){
  const d=await google('https://www.googleapis.com/youtube/v3/channels?part=id,snippet,contentDetails&mine=true',{headers:{Authorization:'Bearer '+token}});
  const ch=d.items?.[0];
  if(d.items?.length!==1||d.nextPageToken||ch?.id!==WAA_ID||ch.snippet?.customUrl?.toLowerCase()!==WAA_HANDLE.toLowerCase()||ch.snippet?.title!==WAA_TITLE||!ch.contentDetails?.relatedPlaylists?.uploads)throw new SafeError('Google did not authorize exactly '+WAA_TITLE+'. No grant saved.',403);
  return ch.contentDetails.relatedPlaylists.uploads;
}
function waaPage(connected){
  return new Response('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+WAA_TITLE+' | YouTube</title><style>body{font:17px system-ui;max-width:38rem;margin:12vh auto;padding:24px;color:#14354b}button{background:#164166;color:white;font:bold 16px system-ui;border:0;border-radius:8px;padding:16px 22px}</style><h1>'+WAA_TITLE+' YouTube</h1><p>'+(connected?'Connected. Cloud publishing is enabled.':'Connect only '+WAA_HANDLE+' to the existing Google publishing app. Select the corresponding brand account when Google prompts for a channel.')+'</p>'+(connected?'':'<form action="/we-are-all-animals/connect" method="get"><button>Continue with Google</button></form>')+'<p><a href="https://www.youtube.com/channel/'+WAA_ID+'">View channel</a></p></html>',{headers:{...headers,'Content-Type':'text/html;charset=utf-8','X-Robots-Tag':'noindex','Content-Security-Policy':"default-src 'none'; style-src 'unsafe-inline'; form-action 'self' https://accounts.google.com; base-uri 'none'; frame-ancestors 'none'"}});
}
export async function waaConnect(r,env,u){
  if(!/^UC[A-Za-z0-9_-]{22}$/.test(WAA_ID)||!/^@[A-Za-z0-9_.-]{3,30}$/.test(WAA_HANDLE))throw new SafeError('Wildlife channel identity has not been configured',503);
  if(u.origin!==WAA_ORIGIN)throw new SafeError('Wrong host',403);
  if(r.method!=='GET')throw new SafeError('Method rejected',405);
  const connected=await readVault(env,WAA_GRANT);
  if(u.pathname==='/we-are-all-animals')return waaPage(connected?.channel===WAA_ID);
  if(connected?.channel===WAA_ID)return new Response(null,{status:303,headers:{...headers,Location:'/we-are-all-animals'}});
  const c=await readVault(env,'config');
  if(!c?.client_id||!c.client_secret)throw new SafeError('Web client unavailable',503);
  if(u.pathname==='/we-are-all-animals/connect'){
    const state='waa.'+random(),verifier=random();
    const value=await seal(env,{state,verifier,expires:Date.now()+600000});
    const p=new URLSearchParams({client_id:c.client_id,redirect_uri:WAA_ORIGIN+'/oauth/callback',response_type:'code',scope:SCOPES.join(' '),state,code_challenge:await hash(verifier),code_challenge_method:'S256',access_type:'offline',prompt:'select_account consent'});
    return new Response(null,{status:303,headers:{...headers,'Set-Cookie':cookie('__Host-waa',value,600),Location:'https://accounts.google.com/o/oauth2/v2/auth?'+p}});
  }
  if(u.pathname!=='/oauth/callback')throw new SafeError('Invalid request',400);
  const enc=getCookie(r,'__Host-waa');
  if(!enc)throw new SafeError('Start again at /we-are-all-animals in the same browser.');
  const grant=await unseal(env,enc);
  const code=u.searchParams.get('code');
  if(grant.expires<Date.now()||grant.state!==u.searchParams.get('state')||!grant.verifier||!code)throw new SafeError('Consent expired or cancelled. Restart at /we-are-all-animals.');
  const t=await google('https://oauth2.googleapis.com/token',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({...c,grant_type:'authorization_code',code,code_verifier:grant.verifier,redirect_uri:WAA_ORIGIN+'/oauth/callback'})});
  if(typeof t.refresh_token!=='string'||typeof t.access_token!=='string'||!SCOPES.every(s=>t.scope?.split(' ').includes(s)))throw new SafeError('Offline read and upload permissions required. Restart at /we-are-all-animals.');
  await waaIdentity(t.access_token);
  await env.DB.prepare('INSERT OR IGNORE INTO vault(name,value) VALUES(?,?)').bind(WAA_GRANT,await seal(env,{channel:WAA_ID,refresh_token:t.refresh_token})).run();
  return new Response(null,{status:303,headers:{...headers,Location:'/we-are-all-animals','Set-Cookie':cookie('__Host-waa','',0)}});
}

// Trusted queue rows are inserted by authorized cloud administrators only.
// No public queue endpoint, no exposed access or refresh tokens.
const WAA_PART_SIZE=8*1024*1024;
const waaSQL=(env,sql,...args)=>env.DB.prepare(sql).bind(...args);
function waaManifest(row){
  const m=JSON.parse(row.manifest);
  const sha=s=>typeof s==='string'&&/^[a-f0-9]{64}$/.test(s);
  if(!/^waa-\d{4}-\d{2}-\d{2}-(?:video|short)-[a-z0-9-]{1,50}$/.test(row.slug)||m.slug!==row.slug||m.title!==row.title||
    m.channel_id!==WAA_ID||m.handle!==WAA_HANDLE||!['video','short'].includes(m.format)||!row.slug.includes('-'+m.format+'-')||typeof m.title!=='string'||m.title.length<6||m.title.length>100||
    typeof m.description!=='string'||m.description.length<100||m.description.length>5000||!Array.isArray(m.tags)||m.tags.some(x=>typeof x!=='string'||x.length>100)||m.tags.join(',').length>450||
    m.made_for_kids!==false||typeof m.altered_or_synthetic_content!=='boolean'||!sha(m.sha256)||!sha(m.index_sha256)||!sha(m.thumbnail_sha256)||!/^([0-9a-f]{40})$/.test(m.media_commit)||!Number.isSafeInteger(m.size)||m.size<8||m.size>512*1024*1024)throw Error('manifest-invalid');
  return m;
}
async function waaMedia(root,name,digest,max,type){
  if(!/^(index\.json|thumbnail\.jpg|part-\d{3}\.bin)$/.test(name))throw Error('asset-name');
  const r=await fetch(root+name,{redirect:'manual',signal:AbortSignal.timeout(90000)});
  if(!r.ok)throw Error('asset-http-'+r.status);
  const value=r.headers.get('content-length'),len=value===null?null:Number(value);
  if(len!==null&&(!Number.isSafeInteger(len)||len<1||len>max)){await r.body?.cancel();throw Error('asset-size');}
  const reader=r.body?.getReader();if(!reader)throw Error('asset-body');
  let pos=0,parts=[],out=len===null?null:new Uint8Array(len);
  for(;;){const {done,value}=await reader.read();if(done)break;if(pos+value.length>max||(out&&pos+value.length>out.length)){await reader.cancel();throw Error('asset-size');}if(out)out.set(value,pos);else parts.push(value);pos+=value.length;}
  if(pos<1||(len!==null&&pos!==len))throw Error('asset-size');
  if(!out){out=new Uint8Array(pos);let i=0;for(const p of parts){out.set(p,i);i+=p.length;}}
  if(hexOf(await crypto.subtle.digest('SHA-256',out))!==digest)throw Error('asset-hash');
  if(type==='video'&&(out.length<8||new TextDecoder().decode(out.subarray(4,8))!=='ftyp'))throw Error('asset-format');
  if(type==='thumbnail'&&(out.length<1000||out[0]!==255||out[1]!==216))throw Error('asset-format');
  return out.buffer;
}
function waaRoot(m){return 'https://raw.githubusercontent.com/ramatladi/videosyndication/'+m.media_commit+'/we-are-all-animals/'+m.slug.slice(4,14)+'/worker/'+m.slug+'/';}
async function waaAssemble(env,m){
  const root=waaRoot(m);
  const bytes=await waaMedia(root,'index.json',m.index_sha256,128*1024,'index');
  const idx=JSON.parse(new TextDecoder().decode(bytes));
  if(idx.channel_id!==WAA_ID||idx.slug!==m.slug||idx.sha256!==m.sha256||idx.size!==m.size||!Array.isArray(idx.parts)||idx.parts.length!==Math.ceil(idx.size/WAA_PART_SIZE))throw Error('index-invalid');
  let total=0;
  for(let i=0;i<idx.parts.length;i++){
    const p=idx.parts[i],expected=Math.min(WAA_PART_SIZE,idx.size-total);
    if(p.name!=='part-'+String(i).padStart(3,'0')+'.bin'||p.size!==expected||!/^[a-f0-9]{64}$/.test(p.sha256))throw Error('index-part');total+=p.size;
  }
  if(total!==m.size)throw Error('index-size');
  const key='we-are-all-animals/verified/'+m.slug+'-'+m.index_sha256.slice(0,16)+'.mp4';
  const upload=await env.MEDIA.createMultipartUpload(key,{httpMetadata:{contentType:'video/mp4'}});
  try{const parts=[];for(let i=0;i<idx.parts.length;i++){const p=idx.parts[i];const b=await waaMedia(root,p.name,p.sha256,p.size,i===0?'video':'part');if(b.byteLength!==p.size)throw Error('part-size');parts.push(await upload.uploadPart(i+1,b));}const result=await upload.complete(parts);if(result.size!==m.size)throw Error('r2-size');}catch(e){try{await upload.abort();}catch{}throw e;}
  const obj=await env.MEDIA.get(key);if(obj?.size!==m.size||!obj.body)throw Error('r2-read');return obj;
}
async function waaAccess(env){
  const g=await readVault(env,WAA_GRANT),c=await readVault(env,'config');
  if(g?.channel!==WAA_ID||!c?.client_id||!c?.client_secret)throw Error('grant');
  const t=await google('https://oauth2.googleapis.com/token',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({...c,grant_type:'refresh_token',refresh_token:g.refresh_token})});
  if(typeof t.access_token!=='string'||!SCOPES.every(s=>t.scope?.split(' ').includes(s)))throw Error('scope');
  return {auth:{Authorization:'Bearer '+t.access_token},uploads:await waaIdentity(t.access_token)};
}
async function waaCheck(env,auth,m,vid){
  const q=(sql,...args)=>waaSQL(env,sql,...args);
  const out=await google('https://www.googleapis.com/youtube/v3/videos?part=snippet,status&id='+encodeURIComponent(vid),{headers:auth});
  const v=out.items?.[0];if(!v||v.id!==vid||v.snippet?.channelId!==WAA_ID||v.snippet?.title!==m.title)throw Error('receipt-identity');
  if(v.status?.uploadStatus==='uploaded'&&v.status?.privacyStatus==='public')return;
  if(v.status?.uploadStatus!=='processed'||v.status?.privacyStatus!=='public'){await q("UPDATE animals_release SET status='review',note='video not public and processed',updated=? WHERE slug=? AND status='checking'",Date.now(),m.slug).run();return;}
  const mark=await q("UPDATE animals_release SET status='thumbnail',note='public and processed; thumbnail pending',updated=? WHERE slug=? AND status='checking'",Date.now(),m.slug).run();if(mark.meta.changes!==1)return;
  let note='public and processed; thumbnail done';
  try{const img=await waaMedia(waaRoot(m),'thumbnail.jpg',m.thumbnail_sha256,2*1024*1024,'thumbnail');await google('https://www.googleapis.com/upload/youtube/v3/thumbnails/set?uploadType=media&videoId='+encodeURIComponent(vid),{method:'POST',headers:{...auth,'Content-Type':'image/jpeg'},body:img});}catch{note='public and processed; thumbnail needs review';}
  await q("UPDATE animals_release SET status='public',note=?,updated=? WHERE slug=? AND status='thumbnail'",note,Date.now(),m.slug).run();
}
// WAA-only durable 8 MiB resumable uploads; no shared handler or cron changes.
const WAA_GOOGLE_CHUNK=8*1024*1024;
const waaObjectKey=m=>'we-are-all-animals/verified/'+m.slug+'-'+m.index_sha256.slice(0,16)+'.mp4';
function waaSessionURL(location){
  const u=new URL(location);
  if(u.origin!=='https://www.googleapis.com'||u.username||u.password||u.hash||u.pathname!=='/upload/youtube/v3/videos'||u.searchParams.get('uploadType')!=='resumable'||u.searchParams.getAll('upload_id').length!==1||!u.searchParams.get('upload_id'))throw Error('invalid-session');
  return u;
}
function waaAckOffset(res,size){
  if(res.status!==308)throw Error('not-ack');
  const range=res.headers.get('range');if(!range)return 0;
  const match=/^bytes=0-(\d+)$/.exec(range);if(!match)throw Error('invalid-ack');
  const end=Number(match[1])+1;if(!Number.isSafeInteger(end)||end<1||end>=size)throw Error('invalid-ack');return end;
}
async function waaVerifiedRef(env,m,obj){
  const key=waaObjectKey(m);
  if(!obj?.body||obj.key!==key||obj.size!==m.size||!obj.etag||!obj.version)throw Error('object-invalid');
  const digestStream=new crypto.DigestStream('SHA-256');const promise=digestStream.digest;promise.catch(()=>{});
  await obj.body.pipeTo(digestStream,{signal:AbortSignal.timeout(120000)});
  if(hexOf(await promise)!==m.sha256)throw Error('object-hash');
  return {key,etag:obj.etag,version:obj.version};
}
async function waaReadRange(env,m,ref,offset,length){
  const obj=await env.MEDIA.get(ref.key,{onlyIf:{etagMatches:ref.etag},range:{offset,length}});
  if(!obj?.body||obj.size!==m.size||obj.etag!==ref.etag||obj.version!==ref.version)throw Error('object-changed');
  const b=await obj.arrayBuffer();if(b.byteLength!==length)throw Error('range-size');return b;
}
function waaResource(m){return {snippet:{title:m.title,description:m.description,tags:m.tags,categoryId:'15',defaultLanguage:'en',defaultAudioLanguage:'en'},status:{privacyStatus:'public',selfDeclaredMadeForKids:false,containsSyntheticMedia:m.altered_or_synthetic_content}};}
async function waaResult(res,m){
  if(![200,201].includes(res.status))throw Error('final-http-'+res.status);
  const v=await res.json();if(!/^[A-Za-z0-9_-]{11}$/.test(v?.id||'')||v.snippet?.channelId!==WAA_ID||v.snippet?.title!==m.title)throw Error('receipt-identity');
  return v.id;
}
async function waaProbe(auth,dest,m){
  return fetch(dest.href,{method:'PUT',headers:{...auth,'Content-Length':'0','Content-Range':'bytes */'+m.size},body:new Uint8Array(0),redirect:'manual',signal:AbortSignal.timeout(30000)});
}
async function waaSendBounded(env,auth,m,ref,dest,record,deadline,probe=true){
  let offset=0;
  if(probe){let p=await waaProbe(auth,dest,m);if([200,201].includes(p.status))return waaResult(p,m);if(p.status!==308)throw Error('probe-http-'+p.status);offset=waaAckOffset(p,m.size);}
  while(offset<m.size){
    if(Date.now()>deadline)return null;
    const length=Math.min(WAA_GOOGLE_CHUNK,m.size-offset),end=offset+length;
    const data=await waaReadRange(env,m,ref,offset,length);let res;
    try{res=await fetch(dest.href,{method:'PUT',headers:{...auth,'Content-Type':'video/mp4','Content-Length':String(length),'Content-Range':'bytes '+offset+'-'+(end-1)+'/'+m.size},body:data,redirect:'manual',signal:AbortSignal.timeout(90000)});}catch{return null;}
    if(res.status>=500||res.status===429||res.headers.has('retry-after'))return null;
    if([200,201].includes(res.status)){if(end!==m.size)throw Error('early-completion');return waaResult(res,m);}
    if(res.status!==308)throw Error('chunk-http-'+res.status);
    const next=waaAckOffset(res,m.size);if(next!==end) return null; // same-session probe on later tick, no uncertain body repeat
    offset=next;await record(offset);
  }
  throw Error('missing-final-receipt');
}
async function waaInventory(env,auth,uploads,m){
  let pageToken=null,matches=[],pages=0;
  do{const url=new URL('https://www.googleapis.com/youtube/v3/playlistItems');url.searchParams.set('part','snippet,contentDetails');url.searchParams.set('maxResults','50');url.searchParams.set('playlistId',uploads);if(pageToken)url.searchParams.set('pageToken',pageToken);
    const list=await google(url.href,{headers:auth});if(!Array.isArray(list.items))throw Error('inventory');
    matches.push(...list.items.filter(x=>x.snippet?.title===m.title));pageToken=list.nextPageToken||null;
    if(++pages>=20&&pageToken)throw Error('inventory-pagination');
  }while(pageToken);
  if(matches.length>1)throw Error('duplicate-review');
  if(!matches.length)return null;
  const vid=matches[0]?.contentDetails?.videoId;if(!/^[A-Za-z0-9_-]{11}$/.test(vid||''))throw Error('inventory-id');
  const v=(await google('https://www.googleapis.com/youtube/v3/videos?part=snippet,status&id='+encodeURIComponent(vid),{headers:auth})).items?.[0];
  if(!v||v.id!==vid||v.snippet?.channelId!==WAA_ID||v.snippet?.title!==m.title||v.snippet?.description!==m.description)throw Error('inventory-match-unverified');
  return vid;
}
export async function waaTick(env){
  const q=(sql,...args)=>waaSQL(env,sql,...args),now=Date.now();
  const row=await q("SELECT r.slug,r.title,r.status,r.video_id,r.manifest,r.note,r.updated FROM animals_release r WHERE r.due<=? AND (r.status IN ('queued','checking') OR (r.status='sending' AND EXISTS(SELECT 1 FROM animals_transfer t WHERE t.slug=r.slug AND t.session IS NOT NULL AND t.lease_until<=?)) OR (r.status='review' AND r.note='blocked at send' AND r.video_id IS NULL AND EXISTS(SELECT 1 FROM animals_recovery x WHERE x.slug=r.slug AND x.used=0 AND x.not_before<=?))) ORDER BY CASE WHEN r.status='checking' THEN 0 WHEN r.status='sending' THEN 1 ELSE 2 END,r.due LIMIT 1",now,now,now).first();
  if(!row)return;
  let stage='manifest',active=false,sessionStored=false;
  try{
    const m=waaManifest(row);const approved=await q('SELECT manifest,review_sha256 FROM animals_approvals WHERE slug=?',row.slug).first();if(approved?.manifest!==row.manifest||!(/^[a-f0-9]{64}$/).test(approved?.review_sha256||''))throw Error('approval');stage='grant';
    const {auth,uploads}=await waaAccess(env);
    if(row.status==='checking'){stage='receipt';await waaCheck(env,auth,m,row.video_id);return;}
    let ref,dest,probe=true;
    if(row.status==='sending'){
      stage='lease';
      const t=await q('SELECT * FROM animals_transfer WHERE slug=?',m.slug).first();if(!t?.session||t.sha256!==m.sha256||t.key!==waaObjectKey(m))throw Error('session-record');
      const lock=await q('UPDATE animals_transfer SET lease_until=? WHERE slug=? AND lease_until<=?',now+240000,m.slug,now).run();if(lock.meta.changes!==1)return;
      ref={key:t.key,etag:t.etag,version:t.object_version};dest=waaSessionURL(await unseal(env,t.session));active=true;sessionStored=true;
    }else{
      stage='inventory';const existing=await waaInventory(env,auth,uploads,m);
      if(existing){const a=await q("UPDATE animals_release SET status='checking',video_id=?,note='authenticated exact upload reconciled',updated=? WHERE slug=? AND status=?",existing,Date.now(),m.slug,row.status).run();if(a.meta.changes===1){stage='receipt';await waaCheck(env,auth,m,existing);}return;}
      let recovery=false;
      if(row.status==='review'){
        const ticket=await q('SELECT * FROM animals_recovery WHERE slug=? AND used=0 AND not_before<=?',m.slug,now).first();
        if(!ticket||ticket.sha256!==m.sha256||ticket.review_sha256!==approved.review_sha256||m.slug!=='waa-2027-01-01-video-elephant-leadership')throw Error('recovery-not-authorized');
        const claim=await q('UPDATE animals_recovery SET used=1,reconciled=? WHERE slug=? AND used=0',now,m.slug).run();if(claim.meta.changes!==1)return;recovery=true;
      }
      const claim=await q("UPDATE animals_release SET status='sending',note=?,updated=? WHERE slug=? AND status=?",recovery?'authenticated inventory clear; one bounded recovery':'assembling verified media',Date.now(),m.slug,row.status).run();if(claim.meta.changes!==1)return;active=true;stage='asset';
      const obj=recovery?await env.MEDIA.get(waaObjectKey(m)):await waaAssemble(env,m);
      ref=await waaVerifiedRef(env,m,obj);
      stage='session-init';
      await q('INSERT INTO animals_transfer(slug,sha256,key,etag,object_version,session,offset,lease_until) VALUES(?,?,?,?,?,NULL,0,?)',m.slug,m.sha256,ref.key,ref.etag,ref.version,now+240000).run();
      const init=await fetch('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',{method:'POST',headers:{...auth,'Content-Type':'application/json','X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':String(m.size)},body:JSON.stringify(waaResource(m)),redirect:'manual',signal:AbortSignal.timeout(30000)});
      if(init.status!==200)throw Error('init-http-'+init.status);dest=waaSessionURL(init.headers.get('location'));
      await q('UPDATE animals_transfer SET session=? WHERE slug=? AND session IS NULL',await seal(env,dest.href),m.slug).run();sessionStored=true;probe=false;
    }
    stage='send-bounded';const record=async offset=>{await q('UPDATE animals_transfer SET offset=?,lease_until=? WHERE slug=?',offset,Date.now()+240000,m.slug).run();};
    const vid=await waaSendBounded(env,auth,m,ref,dest,record,Date.now()+160000,probe);
    if(!vid){await q('UPDATE animals_transfer SET lease_until=0 WHERE slug=?',m.slug).run();await q("UPDATE animals_release SET note='resumable same-session verification pending',updated=? WHERE slug=? AND status='sending'",Date.now(),m.slug).run();return;}
    await q("UPDATE animals_release SET status='checking',video_id=?,note='uploaded via bounded resumable transfer; processing check pending',updated=? WHERE slug=? AND status='sending'",vid,Date.now(),m.slug).run();
    await q('UPDATE animals_transfer SET lease_until=0,offset=? WHERE slug=?',m.size,m.slug).run();stage='receipt';await waaCheck(env,auth,m,vid);
  }catch(e){
    if(stage==='receipt')return;
    // Never create a new session when an existing send is ambiguous. Leave durable session for read-only manual reconciliation on hard error.
    const detail=/^(?:init-http-|probe-http-|chunk-http-|final-http-)\d{3}$|^(?:object-invalid|object-hash|object-changed|range-size|receipt-identity|recovery-not-authorized|inventory-match-unverified|duplicate-review|invalid-session|invalid-ack|inventory-pagination)$/.test(e?.message||'')?': '+e.message:'';
    await q("UPDATE animals_release SET status='review',note=?,updated=? WHERE slug=? AND status=?",stage+detail,Date.now(),row.slug,active?'sending':row.status).run();
    if(sessionStored)await q('UPDATE animals_transfer SET lease_until=0 WHERE slug=?',row.slug).run();
  }
}

// Apple iPhone MacBook: isolated enrollment with the existing Google client.
// Channel ID and handle must be pinned after the owner-authorized Studio rename.
const AIP_ID='UCsBPaRwzqx6znY7SmYh9ytw';
const AIP_HANDLE='@iPhoneMacBookExplained';
const AIP_TITLE='Apple iPhone MacBook';
const AIP_ORIGIN='https://acne-youtube-automation.ramatladi-mphela.workers.dev';
const AIP_GRANT='apple_iphone_macbook_youtube';
async function aipIdentity(token){
  const d=await google('https://www.googleapis.com/youtube/v3/channels?part=id,snippet,contentDetails&mine=true',{headers:{Authorization:'Bearer '+token}});
  const ch=d.items?.[0];
  if(d.items?.length!==1||d.nextPageToken||ch?.id!==AIP_ID||ch.snippet?.customUrl?.toLowerCase()!==AIP_HANDLE.toLowerCase()||ch.snippet?.title!==AIP_TITLE||!ch.contentDetails?.relatedPlaylists?.uploads)throw new SafeError('Google did not authorize exactly '+AIP_TITLE+'. No grant saved.',403);
  return ch.contentDetails.relatedPlaylists.uploads;
}
function aipPage(connected){
  return new Response('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+AIP_TITLE+' | YouTube</title><style>body{font:17px system-ui;max-width:38rem;margin:12vh auto;padding:24px;color:#14354b}button{background:#164166;color:white;font:bold 16px system-ui;border:0;border-radius:8px;padding:16px 22px}</style><h1>'+AIP_TITLE+' YouTube</h1><p>'+(connected?'Connected. Cloud publishing is enabled.':'Connect only '+AIP_HANDLE+' to the existing Google publishing app. Select the corresponding brand account when Google prompts for a channel.')+'</p>'+(connected?'':'<form action="/apple-iphone-macbook/connect" method="get"><button>Continue with Google</button></form>')+'<p><a href="https://www.youtube.com/channel/'+AIP_ID+'">View channel</a></p></html>',{headers:{...headers,'Content-Type':'text/html;charset=utf-8','X-Robots-Tag':'noindex','Content-Security-Policy':"default-src 'none'; style-src 'unsafe-inline'; form-action 'self' https://accounts.google.com; base-uri 'none'; frame-ancestors 'none'"}});
}
export async function aipConnect(r,env,u){
  if(!/^UC[A-Za-z0-9_-]{22}$/.test(AIP_ID)||!/^@[A-Za-z0-9_.-]{3,30}$/.test(AIP_HANDLE))throw new SafeError('Apple channel identity has not been configured',503);
  if(u.origin!==AIP_ORIGIN)throw new SafeError('Wrong host',403);
  if(r.method!=='GET')throw new SafeError('Method rejected',405);
  const connected=await readVault(env,AIP_GRANT);
  if(u.pathname==='/apple-iphone-macbook')return aipPage(connected?.channel===AIP_ID);
  if(connected?.channel===AIP_ID)return new Response(null,{status:303,headers:{...headers,Location:'/apple-iphone-macbook'}});
  const c=await readVault(env,'config');
  if(!c?.client_id||!c.client_secret)throw new SafeError('Web client unavailable',503);
  if(u.pathname==='/apple-iphone-macbook/connect'){
    const state='aip.'+random(),verifier=random();
    const value=await seal(env,{state,verifier,expires:Date.now()+600000});
    const p=new URLSearchParams({client_id:c.client_id,redirect_uri:AIP_ORIGIN+'/oauth/callback',response_type:'code',scope:SCOPES.join(' '),state,code_challenge:await hash(verifier),code_challenge_method:'S256',access_type:'offline',prompt:'select_account consent'});
    return new Response(null,{status:303,headers:{...headers,'Set-Cookie':cookie('__Host-aip',value,600),Location:'https://accounts.google.com/o/oauth2/v2/auth?'+p}});
  }
  if(u.pathname!=='/oauth/callback')throw new SafeError('Invalid request',400);
  const enc=getCookie(r,'__Host-aip');
  if(!enc)throw new SafeError('Start again at /apple-iphone-macbook in the same browser.');
  const grant=await unseal(env,enc);
  const code=u.searchParams.get('code');
  if(grant.expires<Date.now()||grant.state!==u.searchParams.get('state')||!grant.verifier||!code)throw new SafeError('Consent expired or cancelled. Restart at /apple-iphone-macbook.');
  const t=await google('https://oauth2.googleapis.com/token',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({...c,grant_type:'authorization_code',code,code_verifier:grant.verifier,redirect_uri:AIP_ORIGIN+'/oauth/callback'})});
  if(typeof t.refresh_token!=='string'||typeof t.access_token!=='string'||!SCOPES.every(s=>t.scope?.split(' ').includes(s)))throw new SafeError('Offline read and upload permissions required. Restart at /apple-iphone-macbook.');
  await aipIdentity(t.access_token);
  await env.DB.prepare('INSERT OR IGNORE INTO vault(name,value) VALUES(?,?)').bind(AIP_GRANT,await seal(env,{channel:AIP_ID,refresh_token:t.refresh_token})).run();
  return new Response(null,{status:303,headers:{...headers,Location:'/apple-iphone-macbook','Set-Cookie':cookie('__Host-aip','',0)}});
}

// Trusted queue rows are inserted by authorized cloud administrators only.
// No public queue endpoint, no exposed access or refresh tokens.
const AIP_PART_SIZE=8*1024*1024;
const aipSQL=(env,sql,...args)=>env.DB.prepare(sql).bind(...args);
function aipManifest(row){
  const m=JSON.parse(row.manifest);
  const sha=s=>typeof s==='string'&&/^[a-f0-9]{64}$/.test(s);
  if(!/^aip-\d{4}-\d{2}-\d{2}-(?:video|short)-[a-z0-9-]{1,50}$/.test(row.slug)||m.slug!==row.slug||m.title!==row.title||
    m.channel_id!==AIP_ID||m.handle!==AIP_HANDLE||!['video','short'].includes(m.format)||!row.slug.includes('-'+m.format+'-')||typeof m.title!=='string'||m.title.length<6||m.title.length>100||
    typeof m.description!=='string'||m.description.length<100||m.description.length>5000||!Array.isArray(m.tags)||m.tags.some(x=>typeof x!=='string'||x.length>100)||m.tags.join(',').length>450||
    m.made_for_kids!==false||typeof m.altered_or_synthetic_content!=='boolean'||!sha(m.sha256)||!sha(m.index_sha256)||!sha(m.thumbnail_sha256)||!/^([0-9a-f]{40})$/.test(m.media_commit)||!Number.isSafeInteger(m.size)||m.size<8||m.size>512*1024*1024)throw Error('manifest-invalid');
  return m;
}
async function aipMedia(root,name,digest,max,type){
  if(!/^(index\.json|thumbnail\.jpg|part-\d{3}\.bin)$/.test(name))throw Error('asset-name');
  const r=await fetch(root+name,{redirect:'manual',signal:AbortSignal.timeout(90000)});
  if(!r.ok)throw Error('asset-http-'+r.status);
  const value=r.headers.get('content-length'),len=value===null?null:Number(value);
  if(len!==null&&(!Number.isSafeInteger(len)||len<1||len>max)){await r.body?.cancel();throw Error('asset-size');}
  const reader=r.body?.getReader();if(!reader)throw Error('asset-body');
  let pos=0,parts=[],out=len===null?null:new Uint8Array(len);
  for(;;){const {done,value}=await reader.read();if(done)break;if(pos+value.length>max||(out&&pos+value.length>out.length)){await reader.cancel();throw Error('asset-size');}if(out)out.set(value,pos);else parts.push(value);pos+=value.length;}
  if(pos<1||(len!==null&&pos!==len))throw Error('asset-size');
  if(!out){out=new Uint8Array(pos);let i=0;for(const p of parts){out.set(p,i);i+=p.length;}}
  if(hexOf(await crypto.subtle.digest('SHA-256',out))!==digest)throw Error('asset-hash');
  if(type==='video'&&(out.length<8||new TextDecoder().decode(out.subarray(4,8))!=='ftyp'))throw Error('asset-format');
  if(type==='thumbnail'&&(out.length<1000||out[0]!==255||out[1]!==216))throw Error('asset-format');
  return out.buffer;
}
function aipRoot(m){return 'https://raw.githubusercontent.com/ramatladi/videosyndication/'+m.media_commit+'/apple-iphone-macbook/'+m.slug.slice(4,14)+'/worker/'+m.slug+'/';}
async function aipAssemble(env,m){
  const root=aipRoot(m);
  const bytes=await aipMedia(root,'index.json',m.index_sha256,128*1024,'index');
  const idx=JSON.parse(new TextDecoder().decode(bytes));
  if(idx.channel_id!==AIP_ID||idx.slug!==m.slug||idx.sha256!==m.sha256||idx.size!==m.size||!Array.isArray(idx.parts)||idx.parts.length!==Math.ceil(idx.size/AIP_PART_SIZE))throw Error('index-invalid');
  let total=0;
  for(let i=0;i<idx.parts.length;i++){
    const p=idx.parts[i],expected=Math.min(AIP_PART_SIZE,idx.size-total);
    if(p.name!=='part-'+String(i).padStart(3,'0')+'.bin'||p.size!==expected||!/^[a-f0-9]{64}$/.test(p.sha256))throw Error('index-part');total+=p.size;
  }
  if(total!==m.size)throw Error('index-size');
  const key='apple-iphone-macbook/verified/'+m.slug+'-'+m.index_sha256.slice(0,16)+'.mp4';
  const upload=await env.MEDIA.createMultipartUpload(key,{httpMetadata:{contentType:'video/mp4'}});
  try{const parts=[];for(let i=0;i<idx.parts.length;i++){const p=idx.parts[i];const b=await aipMedia(root,p.name,p.sha256,p.size,i===0?'video':'part');if(b.byteLength!==p.size)throw Error('part-size');parts.push(await upload.uploadPart(i+1,b));}const result=await upload.complete(parts);if(result.size!==m.size)throw Error('r2-size');}catch(e){try{await upload.abort();}catch{}throw e;}
  const obj=await env.MEDIA.get(key);if(obj?.size!==m.size||!obj.body)throw Error('r2-read');return obj;
}
async function aipAccess(env){
  const g=await readVault(env,AIP_GRANT),c=await readVault(env,'config');
  if(g?.channel!==AIP_ID||!c?.client_id||!c?.client_secret)throw Error('grant');
  const t=await google('https://oauth2.googleapis.com/token',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({...c,grant_type:'refresh_token',refresh_token:g.refresh_token})});
  if(typeof t.access_token!=='string'||!SCOPES.every(s=>t.scope?.split(' ').includes(s)))throw Error('scope');
  return {auth:{Authorization:'Bearer '+t.access_token},uploads:await aipIdentity(t.access_token)};
}
async function aipCheck(env,auth,m,vid){
  const q=(sql,...args)=>aipSQL(env,sql,...args);
  const out=await google('https://www.googleapis.com/youtube/v3/videos?part=snippet,status&id='+encodeURIComponent(vid),{headers:auth});
  const v=out.items?.[0];if(!v||v.id!==vid||v.snippet?.channelId!==AIP_ID||v.snippet?.title!==m.title||v.snippet?.description!==m.description||v.status?.publishAt)throw Error('receipt-identity');
  if(v.status?.uploadStatus==='uploaded'&&v.status?.privacyStatus==='public')return;
  if(v.status?.uploadStatus!=='processed'||v.status?.privacyStatus!=='public'){await q("UPDATE apple_release SET status='review',note='video not public and processed',updated=? WHERE slug=? AND status='checking'",Date.now(),m.slug).run();return;}
  const mark=await q("UPDATE apple_release SET status='thumbnail',note='public and processed; thumbnail pending',updated=? WHERE slug=? AND status='checking'",Date.now(),m.slug).run();if(mark.meta.changes!==1)return;
  let note='public and processed; thumbnail done';
  try{const img=await aipMedia(aipRoot(m),'thumbnail.jpg',m.thumbnail_sha256,2*1024*1024,'thumbnail');await google('https://www.googleapis.com/upload/youtube/v3/thumbnails/set?uploadType=media&videoId='+encodeURIComponent(vid),{method:'POST',headers:{...auth,'Content-Type':'image/jpeg'},body:img});}catch{note='public and processed; thumbnail needs review';}
  await q("UPDATE apple_release SET status='public',note=?,updated=? WHERE slug=? AND status='thumbnail'",note,Date.now(),m.slug).run();
}
// AIP-only durable 8 MiB resumable uploads; no shared handler or cron changes.
const AIP_GOOGLE_CHUNK=8*1024*1024;
const aipObjectKey=m=>'apple-iphone-macbook/verified/'+m.slug+'-'+m.index_sha256.slice(0,16)+'.mp4';
function aipSessionURL(location){
  const u=new URL(location);
  if(u.origin!=='https://www.googleapis.com'||u.username||u.password||u.hash||u.pathname!=='/upload/youtube/v3/videos'||u.searchParams.get('uploadType')!=='resumable'||u.searchParams.getAll('upload_id').length!==1||!u.searchParams.get('upload_id'))throw Error('invalid-session');
  return u;
}
function aipAckOffset(res,size){
  if(res.status!==308)throw Error('not-ack');
  const range=res.headers.get('range');if(!range)return 0;
  const match=/^bytes=0-(\d+)$/.exec(range);if(!match)throw Error('invalid-ack');
  const end=Number(match[1])+1;if(!Number.isSafeInteger(end)||end<1||end>=size)throw Error('invalid-ack');return end;
}
async function aipVerifiedRef(env,m,obj){
  const key=aipObjectKey(m);
  if(!obj?.body||obj.key!==key||obj.size!==m.size||!obj.etag||!obj.version)throw Error('object-invalid');
  const digestStream=new crypto.DigestStream('SHA-256');const promise=digestStream.digest;promise.catch(()=>{});
  await obj.body.pipeTo(digestStream,{signal:AbortSignal.timeout(120000)});
  if(hexOf(await promise)!==m.sha256)throw Error('object-hash');
  return {key,etag:obj.etag,version:obj.version};
}
async function aipReadRange(env,m,ref,offset,length){
  const obj=await env.MEDIA.get(ref.key,{onlyIf:{etagMatches:ref.etag},range:{offset,length}});
  if(!obj?.body||obj.size!==m.size||obj.etag!==ref.etag||obj.version!==ref.version)throw Error('object-changed');
  const b=await obj.arrayBuffer();if(b.byteLength!==length)throw Error('range-size');return b;
}
function aipResource(m){return {snippet:{title:m.title,description:m.description,tags:m.tags,categoryId:'28',defaultLanguage:'en',defaultAudioLanguage:'en'},status:{privacyStatus:'public',selfDeclaredMadeForKids:false,containsSyntheticMedia:m.altered_or_synthetic_content}};}
async function aipResult(res,m){
  if(![200,201].includes(res.status))throw Error('final-http-'+res.status);
  const v=await res.json();if(!/^[A-Za-z0-9_-]{11}$/.test(v?.id||'')||v.snippet?.channelId!==AIP_ID||v.snippet?.title!==m.title)throw Error('receipt-identity');
  return v.id;
}
async function aipProbe(auth,dest,m){
  return fetch(dest.href,{method:'PUT',headers:{...auth,'Content-Length':'0','Content-Range':'bytes */'+m.size},body:new Uint8Array(0),redirect:'manual',signal:AbortSignal.timeout(30000)});
}
async function aipSendBounded(env,auth,m,ref,dest,record,deadline,probe=true){
  let offset=0;
  if(probe){let p=await aipProbe(auth,dest,m);if([200,201].includes(p.status))return aipResult(p,m);if(p.status!==308)throw Error('probe-http-'+p.status);offset=aipAckOffset(p,m.size);}
  while(offset<m.size){
    if(Date.now()>deadline)return null;
    const length=Math.min(AIP_GOOGLE_CHUNK,m.size-offset),end=offset+length;
    const data=await aipReadRange(env,m,ref,offset,length);let res;
    try{res=await fetch(dest.href,{method:'PUT',headers:{...auth,'Content-Type':'video/mp4','Content-Length':String(length),'Content-Range':'bytes '+offset+'-'+(end-1)+'/'+m.size},body:data,redirect:'manual',signal:AbortSignal.timeout(90000)});}catch{return null;}
    if(res.status>=500||res.status===429||res.headers.has('retry-after'))return null;
    if([200,201].includes(res.status)){if(end!==m.size)throw Error('early-completion');return aipResult(res,m);}
    if(res.status!==308)throw Error('chunk-http-'+res.status);
    const next=aipAckOffset(res,m.size);if(next!==end) return null; // same-session probe on later tick, no uncertain body repeat
    offset=next;await record(offset);
  }
  throw Error('missing-final-receipt');
}
async function aipInventory(env,auth,uploads,m){
  let pageToken=null,matches=[],pages=0;
  do{const url=new URL('https://www.googleapis.com/youtube/v3/playlistItems');url.searchParams.set('part','snippet,contentDetails');url.searchParams.set('maxResults','50');url.searchParams.set('playlistId',uploads);if(pageToken)url.searchParams.set('pageToken',pageToken);
    const list=await google(url.href,{headers:auth});if(!Array.isArray(list.items))throw Error('inventory');
    matches.push(...list.items.filter(x=>x.snippet?.title===m.title));pageToken=list.nextPageToken||null;
    if(++pages>=20&&pageToken)throw Error('inventory-pagination');
  }while(pageToken);
  if(matches.length>1)throw Error('duplicate-review');
  if(!matches.length)return null;
  const vid=matches[0]?.contentDetails?.videoId;if(!/^[A-Za-z0-9_-]{11}$/.test(vid||''))throw Error('inventory-id');
  const v=(await google('https://www.googleapis.com/youtube/v3/videos?part=snippet,status&id='+encodeURIComponent(vid),{headers:auth})).items?.[0];
  if(!v||v.id!==vid||v.snippet?.channelId!==AIP_ID||v.snippet?.title!==m.title||v.snippet?.description!==m.description)throw Error('inventory-match-unverified');
  return vid;
}
export async function aipTick(env){
  const q=(sql,...args)=>aipSQL(env,sql,...args),now=Date.now();
  const row=await q("SELECT r.slug,r.title,r.status,r.video_id,r.manifest,r.note,r.updated FROM apple_release r WHERE r.due<=? AND (r.status IN ('queued','checking') OR (r.status='sending' AND EXISTS(SELECT 1 FROM apple_transfer t WHERE t.slug=r.slug AND t.session IS NOT NULL AND t.lease_until<=?))) ORDER BY CASE WHEN r.status='checking' THEN 0 WHEN r.status='sending' THEN 1 ELSE 2 END,r.due LIMIT 1",now,now).first();
  if(!row)return;
  let stage='manifest',active=false,sessionStored=false;
  try{
    const m=aipManifest(row);const approved=await q('SELECT manifest,review_sha256 FROM apple_approvals WHERE slug=?',row.slug).first();if(approved?.manifest!==row.manifest||!(/^[a-f0-9]{64}$/).test(approved?.review_sha256||''))throw Error('approval');stage='grant';
    const {auth,uploads}=await aipAccess(env);
    if(row.status==='checking'){stage='receipt';await aipCheck(env,auth,m,row.video_id);return;}
    let ref,dest,probe=true;
    if(row.status==='sending'){
      stage='lease';
      const t=await q('SELECT * FROM apple_transfer WHERE slug=?',m.slug).first();if(!t?.session||t.sha256!==m.sha256||t.key!==aipObjectKey(m))throw Error('session-record');
      const lock=await q('UPDATE apple_transfer SET lease_until=? WHERE slug=? AND lease_until<=?',now+240000,m.slug,now).run();if(lock.meta.changes!==1)return;
      ref={key:t.key,etag:t.etag,version:t.object_version};dest=aipSessionURL(await unseal(env,t.session));active=true;sessionStored=true;
    }else{
      stage='inventory';const existing=await aipInventory(env,auth,uploads,m);
      if(existing){const a=await q("UPDATE apple_release SET status='checking',video_id=?,note='authenticated exact upload reconciled',updated=? WHERE slug=? AND status=?",existing,Date.now(),m.slug,row.status).run();if(a.meta.changes===1){stage='receipt';await aipCheck(env,auth,m,existing);}return;}
      const claim=await q("UPDATE apple_release SET status='sending',note=?,updated=? WHERE slug=? AND status=?",'assembling verified media',Date.now(),m.slug,row.status).run();if(claim.meta.changes!==1)return;active=true;stage='asset';
      const obj=await aipAssemble(env,m);
      ref=await aipVerifiedRef(env,m,obj);
      stage='session-init';
      await q('INSERT INTO apple_transfer(slug,sha256,key,etag,object_version,session,offset,lease_until) VALUES(?,?,?,?,?,NULL,0,?)',m.slug,m.sha256,ref.key,ref.etag,ref.version,now+240000).run();
      const init=await fetch('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',{method:'POST',headers:{...auth,'Content-Type':'application/json','X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':String(m.size)},body:JSON.stringify(aipResource(m)),redirect:'manual',signal:AbortSignal.timeout(30000)});
      if(init.status!==200)throw Error('init-http-'+init.status);dest=aipSessionURL(init.headers.get('location'));
      await q('UPDATE apple_transfer SET session=? WHERE slug=? AND session IS NULL',await seal(env,dest.href),m.slug).run();sessionStored=true;probe=false;
    }
    stage='send-bounded';const record=async offset=>{await q('UPDATE apple_transfer SET offset=?,lease_until=? WHERE slug=?',offset,Date.now()+240000,m.slug).run();};
    const vid=await aipSendBounded(env,auth,m,ref,dest,record,Date.now()+160000,probe);
    if(!vid){await q('UPDATE apple_transfer SET lease_until=0 WHERE slug=?',m.slug).run();await q("UPDATE apple_release SET note='resumable same-session verification pending',updated=? WHERE slug=? AND status='sending'",Date.now(),m.slug).run();return;}
    await q("UPDATE apple_release SET status='checking',video_id=?,note='uploaded via bounded resumable transfer; processing check pending',updated=? WHERE slug=? AND status='sending'",vid,Date.now(),m.slug).run();
    await q('UPDATE apple_transfer SET lease_until=0,offset=? WHERE slug=?',m.size,m.slug).run();stage='receipt';await aipCheck(env,auth,m,vid);
  }catch(e){
    if(stage==='receipt')return;
    // Never create a new session when an existing send is ambiguous. Leave durable session for read-only manual reconciliation on hard error.
    const detail=/^(?:init-http-|probe-http-|chunk-http-|final-http-)\d{3}$|^(?:object-invalid|object-hash|object-changed|range-size|receipt-identity|inventory-match-unverified|duplicate-review|invalid-session|invalid-ack|inventory-pagination)$/.test(e?.message||'')?': '+e.message:'';
    await q("UPDATE apple_release SET status='review',note=?,updated=? WHERE slug=? AND status=?",stage+detail,Date.now(),row.slug,active?'sending':row.status).run();
    if(sessionStored)await q('UPDATE apple_transfer SET lease_until=0 WHERE slug=?',row.slug).run();
  }
}
