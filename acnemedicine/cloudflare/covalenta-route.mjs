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
