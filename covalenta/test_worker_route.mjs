import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const base=readFileSync(new URL('../acnemedicine/cloudflare/worker.mjs',import.meta.url),'utf8');
const route=readFileSync(new URL('../acnemedicine/cloudflare/covalenta-route.mjs',import.meta.url),'utf8');
const anchor="  if(path==='/rtl'||path==='/rtl/connect'||(path==='/oauth/callback'&&u.searchParams.get('state')?.startsWith('rtl.')))return rtlConnect(r,env,u);";
assert.equal(base.split(anchor).length,2);
const line="  if(path==='/covalenta'||path==='/covalenta/connect'||path==='/covalenta/token'||(path==='/oauth/callback'&&u.searchParams.get('state')?.startsWith('cov.')))return covConnect(r,env,u);\n";
const {default:w,covOidc,seal,unseal}=await import('data:text/javascript;base64,'+Buffer.from(base.replace(anchor,line+anchor)+route).toString('base64'));
const origin='https://acne-youtube-automation.ramatladi-mphela.workers.dev',id='UCDzutTIwngH6L7mmPuYSjPA',repo='ramatladi/videosyndication',scope='https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly';
const origFetch=globalThis.fetch;
const kp=await crypto.subtle.generateKey({name:'RSASSA-PKCS1-v1_5',modulusLength:2048,publicExponent:new Uint8Array([1,0,1]),hash:'SHA-256'},true,['sign','verify']);
const jwk={...await crypto.subtle.exportKey('jwk',kp.publicKey),kid:'demo',alg:'RS256',use:'sig'};
const b64=x=>Buffer.from(x).toString('base64url');
const now=Math.floor(Date.now()/1000);
const claims={iss:'https://token.actions.githubusercontent.com',aud:'urn:royal-rs:youtube:covalenta',sub:'repo:'+repo+':ref:refs/heads/main',repository:repo,repository_id:'1411138832',repository_owner_id:'60262099',ref:'refs/heads/main',runner_environment:'github-hosted',workflow_ref:repo+'/.github/workflows/covalenta.yml@refs/heads/main',event_name:'schedule',exp:now+300,iat:now,nbf:now};
const jwt=async(p={},h={})=>{const s=b64(JSON.stringify({alg:'RS256',kid:'demo',...h}))+'.'+b64(JSON.stringify({...claims,...p}));return s+'.'+b64(await crypto.subtle.sign('RSASSA-PKCS1-v1_5',kp.privateKey,new TextEncoder().encode(s)))};
const request=async(p={},h={})=>new Request(origin+'/covalenta/token',{method:'POST',headers:{authorization:'Bearer '+await jwt(p,h)}});
const keys=async (u,o)=>{assert.equal(o.redirect,'manual');assert.equal(u,'https://token.actions.githubusercontent.com/.well-known/jwks');return Response.json({keys:[jwk]})};
test('exact GitHub claims and signature',async()=>{
  await covOidc(await request(),keys,now);
  await covOidc(await request({sub:'repo:ramatladi@60262099/videosyndication@1411138832:ref:refs/heads/main'}),keys,now);
  await assert.rejects(covOidc(await request({sub:'repo:ramatladi@60262099/videosyndication@0:ref:refs/heads/main'}),keys,now),/runner required/);
  await covOidc(await request({workflow_ref:repo+'/.github/workflows/covalenta-first-release.yml@refs/heads/main',event_name:'push'}),keys,now);
  for(const p of [{aud:'different'},{repository_id:'0'},{repository_owner_id:'0'},{ref:'refs/heads/test'},{event_name:'pull_request'},{runner_environment:'self-hosted'},{workflow_ref:repo+'/.github/workflows/other.yml@refs/heads/main'},{sub:'wrong'},{exp:now-1},{iat:now+1000},{nbf:now+1000}])await assert.rejects(covOidc(await request(p),keys,now),/runner required/);
  await assert.rejects(covOidc(await request({}, {alg:'none'}),keys,now),/runner required/);
  let token=await jwt();token=token.slice(0,-6)+'aaaaaa';
  await assert.rejects(covOidc(new Request(origin+'/covalenta/token',{method:'POST',headers:{authorization:'Bearer '+token}}),keys,now),/runner required/);
});
test('isolated Google consent flow and broker',async()=>{
  const records=new Map();
  const env={VAULT_KEY:b64(crypto.getRandomValues(new Uint8Array(32))),DB:{prepare(sql){return {bind(...args){return {async first(){assert.match(sql,/SELECT value FROM vault/);return records.has(args[0])?{value:records.get(args[0])}:null},async run(){assert.match(sql,/INSERT OR IGNORE INTO vault/);assert.equal(args[0],'covalenta_youtube');if(!records.has(args[0]))records.set(args[0],args[1]);return {meta:{changes:1}}}}}}}}};
  records.set('config',await seal(env,{client_id:'demo-client.apps.googleusercontent.com',client_secret:'demo-secret'}));
  records.set('youtube',await seal(env,{refresh_token:'do-not-touch'}));records.set('rtl_youtube',await seal(env,{refresh_token:'do-not-touch-rtl'}));
  const other=Array.from(records.entries());let identity=id,tokenRequests=0;
  globalThis.fetch=async (url,opt)=>{let u=new URL(url);if(u.hostname==='token.actions.githubusercontent.com')return keys(url,opt);
    if(u.hostname==='oauth2.googleapis.com'){tokenRequests++;assert.equal(new URLSearchParams(opt.body).get('client_secret'),'demo-secret');return Response.json({access_token:'test-access',refresh_token:'test-refresh',scope,expires_in:3599})}
    assert.equal(u.hostname,'www.googleapis.com');return Response.json({items:[{id:identity,snippet:{customUrl:'@CovalentaGlobal'},contentDetails:{relatedPlaylists:{uploads:'test-upload'}}}]});
  };
  try{
    const entry=await w.fetch(new Request(origin+'/covalenta'),env);assert.equal(entry.status,200);assert.match(await entry.text(),/Continue with Google/);
    const denied=await w.fetch(new Request(origin+'/covalenta/token',{method:'POST'}),env);assert.equal(denied.status,403);assert.equal(tokenRequests,0);
    const pending=await w.fetch(await request(),env);assert.equal(pending.status,409);assert.equal(tokenRequests,0);
    const start=await w.fetch(new Request(origin+'/covalenta/connect'),env);assert.equal(start.status,303);
    const loc=new URL(start.headers.get('location'));assert.equal(loc.origin,'https://accounts.google.com');assert.equal(loc.searchParams.get('redirect_uri'),origin+'/oauth/callback');assert.equal(loc.searchParams.get('code_challenge_method'),'S256');assert.equal(loc.searchParams.get('access_type'),'offline');
    const cookie=start.headers.get('set-cookie').split(';')[0];const state=loc.searchParams.get('state');
    const cb=new Request(origin+'/oauth/callback?state='+state+'&code=mock-code',{headers:{cookie}});
    const wrong=await w.fetch(new Request(origin+'/oauth/callback?state='+state+'&code=mock-code'),env);assert.equal(wrong.status,400);
    identity='UC-wrong';const bad=await w.fetch(cb,env);assert.equal(bad.status,403);assert.equal(records.has('covalenta_youtube'),false);
    identity=id;const good=await w.fetch(cb,env);assert.equal(good.status,303);assert.deepEqual(await unseal(env,records.get('covalenta_youtube')),{channel:id,refresh_token:'test-refresh'});
    for(const [k,v] of other)assert.equal(records.get(k),v);
    const connected=await w.fetch(new Request(origin+'/covalenta'),env);assert.match(await connected.text(),/Connected/);
    const tok=await w.fetch(await request(),env);assert.equal(tok.status,200);assert.deepEqual(await tok.json(),{channel_id:id,access_token:'test-access',expires_in:3599});assert.equal(tok.headers.get('cache-control'),'no-store');
    identity='UC-wrong';const no=await w.fetch(await request(),env);assert.equal(no.status,403);
  }finally{globalThis.fetch=origFetch;}
});
