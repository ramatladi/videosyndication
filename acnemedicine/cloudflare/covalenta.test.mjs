import {DatabaseSync} from 'node:sqlite';
import assert from 'node:assert/strict';
import worker,{seal,unseal} from './worker.mjs';
const db=new DatabaseSync(':memory:');db.exec('CREATE TABLE vault(name TEXT PRIMARY KEY,value TEXT)');
const env={VAULT_KEY:Buffer.alloc(32,9).toString('base64url'),DB:{prepare:sql=>({bind:(...a)=>({first:()=>db.prepare(sql).get(...a),run:()=>db.prepare(sql).run(...a)})})}};
db.prepare('INSERT INTO vault VALUES(?,?)').run('config',await seal(env,{client_id:'fixture',client_secret:'fixture-secret'}));
const origin='https://acne-youtube-automation.ramatladi-mphela.workers.dev',COV='UCDzutTIwngH6L7mmPuYSjPA';
const saved=()=>db.prepare("SELECT value FROM vault WHERE name='cov_youtube'").get();
const {publicKey,privateKey}=await crypto.subtle.generateKey({name:'RSASSA-PKCS1-v1_5',modulusLength:2048,publicExponent:new Uint8Array([1,0,1]),hash:'SHA-256'},true,['sign','verify']);
const other=await crypto.subtle.generateKey({name:'RSASSA-PKCS1-v1_5',modulusLength:2048,publicExponent:new Uint8Array([1,0,1]),hash:'SHA-256'},true,['sign','verify']);
const jwk={...await crypto.subtle.exportKey('jwk',publicKey),kid:'k1'};
let id='wrong',scope='https://www.googleapis.com/auth/youtube.readonly https://www.googleapis.com/auth/youtube.upload';
globalThis.fetch=async(url,o)=>{const u=new URL(url);
  if(u.pathname==='/.well-known/jwks')return Response.json({keys:[jwk]});
  if(u.pathname==='/token')return Response.json({scope,refresh_token:'fixture-refresh',access_token:'fixture-access'});
  if(u.pathname.endsWith('/channels'))return Response.json({items:[{id,snippet:{customUrl:'@x'}}]});
  throw Error('unexpected '+url);};
const get=(p,h={})=>worker.fetch(new Request(origin+p,{headers:h}),env);
assert.equal((await worker.fetch(new Request('https://publish.acnemedicine.co.za/covalenta'),env)).headers.get('location'),origin+'/covalenta');
assert.match(await (await get('/covalenta')).text(),/Continue with Google/);
const start=await get('/covalenta/connect'),loc=new URL(start.headers.get('location')),state=loc.searchParams.get('state'),Cookie=start.headers.get('set-cookie').split(';')[0];
assert.equal(loc.origin,'https://accounts.google.com');assert.equal(loc.searchParams.get('redirect_uri'),origin+'/oauth/callback');assert.ok(!loc.href.includes('fixture-secret'));
assert.equal((await get('/oauth/callback?code=x&state='+state)).status,400);            // no cookie
assert.equal((await get('/oauth/callback?code=x&state=cov.bad',{Cookie})).status,400);   // wrong state
assert.equal((await get('/oauth/callback?code=x&state='+state,{Cookie})).status,403);    // another channel
id=COV;const full=scope;scope=full.split(' ')[0];assert.equal((await get('/oauth/callback?code=x&state='+state,{Cookie})).status,400);scope=full;
assert.equal(saved(),undefined);
const enc=x=>Buffer.from(typeof x==='string'?x:JSON.stringify(x)).toString('base64url');
const good={iss:'https://token.actions.githubusercontent.com',aud:'covalenta-youtube',repository:'ramatladi/videosyndication',ref:'refs/heads/main',workflow_ref:'ramatladi/videosyndication/.github/workflows/covalenta.yml@refs/heads/main',event_name:'schedule',nbf:Date.now()/1000-5,exp:Date.now()/1000+300};
const jwt=async(c={},h={},k=privateKey)=>{const b=enc({alg:'RS256',kid:'k1',...h})+'.'+enc({...good,...c});return b+'.'+Buffer.from(await crypto.subtle.sign('RSASSA-PKCS1-v1_5',k,Buffer.from(b))).toString('base64url');};
const ask=(t,method='POST')=>worker.fetch(new Request(origin+'/covalenta/token',{method,headers:t?{Authorization:'Bearer '+t}:{}}),env);
assert.deepEqual(await (await ask(await jwt())).json(),{connected:false});
assert.equal((await get('/oauth/callback?code=x&state='+state,{Cookie})).status,303);
assert.equal((await unseal(env,saved().value)).refresh_token,'fixture-refresh');assert.ok(!saved().value.includes('fixture-refresh'));
assert.match(await (await get('/covalenta')).text(),/Channel connected/);
const ok=await ask(await jwt());assert.deepEqual(await ok.json(),{connected:true,channel:COV,access_token:'fixture-access'});assert.equal(ok.headers.get('cache-control'),'no-store');
for(const bad of [null,'a.b.c',await jwt({},{},other.privateKey),await jwt({},{alg:'none'}),await jwt({},{alg:'HS256'}),await jwt({},{kid:'k2'}),await jwt({exp:1}),await jwt({nbf:Date.now()/1000+900}),await jwt({aud:'x'}),await jwt({iss:'https://evil.example'}),await jwt({repository:'evil/videosyndication'}),await jwt({ref:'refs/heads/x'}),await jwt({workflow_ref:good.workflow_ref.replace('covalenta','other')}),await jwt({event_name:'pull_request'})])
  assert.equal((await ask(bad)).status,403);
assert.equal((await ask(await jwt(),'GET')).status,404);
console.log('Covalenta: consent, channel match, encryption and caller identity passed');
