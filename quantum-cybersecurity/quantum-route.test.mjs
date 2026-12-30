import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
const origin='https://acne-youtube-automation.ramatladi-mphela.workers.dev';
const id='UC0123456789012345678901',handle='@QuantumCybersecurity';
const scope='https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly';
const base=await fs.readFile(new URL('../acnemedicine/cloudflare/worker.mjs',import.meta.url),'utf8');
const overlay=(await fs.readFile(new URL('../acnemedicine/cloudflare/quantum-route.mjs',import.meta.url),'utf8')).replace(/const QCY_ID='[^']+';/,"const QCY_ID='"+id+"';").replace(/const QCY_HANDLE='[^']+';/,"const QCY_HANDLE='"+handle+"';");
const source=base.replace("const u=new URL(r.url), path=u.pathname;","const u=new URL(r.url), path=u.pathname;\n  if(path==='/quantum'||path==='/quantum/connect'||(path==='/oauth/callback'&&u.searchParams.get('state')?.startsWith('qcy.')))return qcyConnect(r,env,u);")+ '\n'+overlay;
const {default:w,seal,unseal}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
test('isolated OAuth: exact id, title and handle, state, offline scope and no overwrite',async()=>{
  const records=new Map();
  const env={VAULT_KEY:Buffer.from(crypto.getRandomValues(new Uint8Array(32))).toString('base64url'),DB:{prepare(sql){return {bind(...args){return {async first(){assert.match(sql,/SELECT value FROM vault/);return records.has(args[0])?{value:records.get(args[0])}:null;},async run(){assert.match(sql,/INSERT OR IGNORE INTO vault/);assert.equal(args[0],'quantum_cybersecurity_youtube');if(!records.has(args[0]))records.set(args[0],args[1]);return {meta:{changes:1}};}}}}}}};
  for(const [k,v] of Object.entries({config:{client_id:'demo.apps.googleusercontent.com',client_secret:'demo-only-secret'},youtube:{refresh_token:'untouched'},covalenta_youtube:{refresh_token:'untouched-cov'},tte_youtube:{refresh_token:'untouched-tte'}}))records.set(k,await seal(env,v));
  const before=[...records];
  let identity=id,title='Post-Quantum Cybersecurity Experts',h=handle,grantedScope=scope,tokenRequests=0;
  const original=globalThis.fetch;
  globalThis.fetch=async(url,opts={})=>{const u=new URL(url);if(u.hostname==='oauth2.googleapis.com'){tokenRequests++;const p=new URLSearchParams(opts.body);assert.equal(p.get('redirect_uri'),origin+'/oauth/callback');assert.equal(p.get('grant_type'),'authorization_code');return Response.json({access_token:'fake-access',refresh_token:'fake-refresh',scope:grantedScope});}assert.equal(u.hostname,'www.googleapis.com');return Response.json({items:[{id:identity,snippet:{title,customUrl:h},contentDetails:{relatedPlaylists:{uploads:'demo'}}}]});};
  try{
    const entry=await w.fetch(new Request(origin+'/quantum'),env);assert.equal(entry.status,200);assert.match(await entry.text(),/Post-Quantum Cybersecurity Experts/);
    const post=await w.fetch(new Request(origin+'/quantum/connect',{method:'POST'}),env);assert.equal(post.status,405);
    const start=await w.fetch(new Request(origin+'/quantum/connect'),env);assert.equal(start.status,303);
    const loc=new URL(start.headers.get('location'));assert.equal(loc.origin,'https://accounts.google.com');assert.equal(loc.searchParams.get('code_challenge_method'),'S256');assert.equal(loc.searchParams.get('access_type'),'offline');
    const cookie=start.headers.get('set-cookie').split(';')[0],state=loc.searchParams.get('state');assert.match(state,/^qcy\./);
    const cb=()=>new Request(origin+'/oauth/callback?state='+state+'&code=fake-code',{headers:{cookie}});
    const absent=await w.fetch(new Request(origin+'/oauth/callback?state='+state+'&code=fake-code'),env);assert.equal(absent.status,400);assert.equal(tokenRequests,0);
    identity='UC1111111111111111111111';assert.equal((await w.fetch(cb(),env)).status,403);identity=id;
    title='Other';assert.equal((await w.fetch(cb(),env)).status,403);title='Quantum Cybersecurity';assert.equal((await w.fetch(cb(),env)).status,403);title='Post-Quantum Cybersecurity Experts';
    h='@Other';assert.equal((await w.fetch(cb(),env)).status,403);h=handle;
    grantedScope='';assert.equal((await w.fetch(cb(),env)).status,400);grantedScope=scope;
    assert.equal(records.has('quantum_cybersecurity_youtube'),false);
    const ok=await w.fetch(cb(),env);assert.equal(ok.status,303);assert.deepEqual(await unseal(env,records.get('quantum_cybersecurity_youtube')),{channel:id,refresh_token:'fake-refresh'});
    const saved=records.get('quantum_cybersecurity_youtube'),calls=tokenRequests;
    assert.equal((await w.fetch(cb(),env)).status,303);assert.equal(tokenRequests,calls);assert.equal(records.get('quantum_cybersecurity_youtube'),saved);
    for(const [k,v] of before)assert.equal(records.get(k),v);
    assert.match(await (await w.fetch(new Request(origin+'/quantum'),env)).text(),/Connected/);
  }finally{globalThis.fetch=original;}
});
