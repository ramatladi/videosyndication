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
