import {DatabaseSync} from 'node:sqlite';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import worker,{seal,rtlTick} from './worker.mjs';
const db=new DatabaseSync(':memory:');
db.exec("CREATE TABLE vault(name TEXT PRIMARY KEY,value TEXT);CREATE TABLE IF NOT EXISTS rtl_jobs(id TEXT PRIMARY KEY,kind TEXT NOT NULL CHECK(kind IN ('film','short')),title TEXT NOT NULL UNIQUE,description TEXT NOT NULL,prefix TEXT NOT NULL UNIQUE CHECK(prefix LIKE 'rtl-%'),parts INTEGER NOT NULL CHECK(parts BETWEEN 1 AND 45),size INTEGER NOT NULL CHECK(size BETWEEN 1 AND 25000000),sha TEXT NOT NULL UNIQUE,synthetic INTEGER NOT NULL DEFAULT 0,due INTEGER NOT NULL,status TEXT NOT NULL DEFAULT 'queued',day TEXT,video_id TEXT,UNIQUE(kind,day))");
const env={VAULT_KEY:Buffer.alloc(32,9).toString('base64url'),DB:{prepare(sql){return {bind(...args){const stmt=db.prepare(sql);return {first:()=>stmt.get(...args),all:()=>({results:stmt.all(...args)}),run:()=>({meta:stmt.run(...args)})}}}}},MEDIA:{get:async()=>({arrayBuffer:async()=>Buffer.from('abc')})}};
db.prepare('INSERT INTO vault VALUES(?,?)').run('config',await seal(env,{client_id:'fixture',client_secret:'fixture'}));
const origin='https://acne-youtube-automation.ramatladi-mphela.workers.dev';
for(const path of ['/rtl','/rtl/connect']){
  const legacy=await worker.fetch(new Request('https://publish.acnemedicine.co.za'+path+'?unsafe=drop'),env);
  assert.equal(legacy.status,303);
  assert.equal(legacy.headers.get('location'),origin+path);
  assert.equal(legacy.headers.get('set-cookie'),null);
}
const landing=await worker.fetch(new Request(origin+'/rtl'),env);
assert.match(await landing.text(),/method="get" action="\/rtl\/connect"/);
const direct=await worker.fetch(new Request(origin+'/rtl/connect'),env);
assert.equal(direct.status,303);
assert.equal(new URL(direct.headers.get('location')).searchParams.get('redirect_uri'),origin+'/oauth/callback');
assert.equal(new URL(direct.headers.get('location')).origin,'https://accounts.google.com');
assert.match(direct.headers.get('set-cookie'),/HttpOnly; Secure; SameSite=Lax/);
const stale=await worker.fetch(new Request(origin+'/rtl/connect',{method:'POST',headers:{Origin:'null'}}),env);
assert.equal(stale.headers.get('location'),'/rtl');
const start=await worker.fetch(new Request(origin+'/rtl/connect',{method:'POST',headers:{Origin:origin}}),env);
assert.equal(start.status,303);
const state=new URL(start.headers.get('location')).searchParams.get('state');
const callback=s=>worker.fetch(new Request(origin+'/oauth/callback?code=example&state='+s,{headers:{Cookie:start.headers.get('set-cookie').split(';')[0]}}),env);
assert.equal((await callback('rtl.bad')).status,400);
let mode='normal',id='wrong',uploads=0,items=[],sha=createHash('sha256').update('abc').digest('hex');
globalThis.fetch=async(url,opts)=>{
 const u=new URL(url);
 if(opts.body?.get?.('grant_type')==='authorization_code')assert.equal(opts.body.get('redirect_uri'),origin+'/oauth/callback');
 if(u.pathname.endsWith('/token'))return Response.json({scope:'https://www.googleapis.com/auth/youtube.readonly https://www.googleapis.com/auth/youtube.upload',refresh_token:'test',access_token:'test'});
 if(u.searchParams.has('forHandle')){
   assert.equal(u.searchParams.get('forHandle'),'@RealTrillionaireLuxuryTV');
   return Response.json({items:[{id:mode==='legacy'?id:'wrong'}]});
 }
 if(u.pathname.endsWith('/channels')&&mode==='empty')return Response.json({items:[]});
 if(u.pathname.endsWith('/channels')&&mode==='multiple')return Response.json({items:[{id},{id:'other'}]});
 if(u.pathname.endsWith('/channels'))return Response.json({items:[{id,snippet:{customUrl:mode==='normal'?'@RealTrillionaireLuxuryTV':undefined},contentDetails:{relatedPlaylists:{uploads:'test'}}}]});
 if(u.pathname.endsWith('/playlistItems'))return Response.json({items});
 if(u.pathname.startsWith('/upload/'))return new Response('',{headers:{location:'https://www.googleapis.com/session'}});
 if(u.pathname==='/session'){uploads++;return Response.json({id:'testvideo',snippet:{channelId:id}})}
 if(u.pathname.endsWith('/videos'))return Response.json({items:[{snippet:{channelId:id},status:{privacyStatus:'public',uploadStatus:'processed'}}]});
 throw Error('unexpected URL');
};
const status=()=>db.prepare('SELECT status FROM rtl_jobs').get().status;
db.prepare("INSERT INTO rtl_jobs(id,kind,title,description,prefix,parts,size,sha,due) VALUES('test','film','New film','description','rtl-test',1,3,?,0)").run(sha);
const mismatch=await callback(state);
assert.equal(mismatch.status,403);
const reason=(await mismatch.json()).error;
assert.ok(reason.includes('(wrong)')&&!reason.includes('fixture'));
await rtlTick(env);assert.equal(uploads,0);assert.equal(status(),'queued');
id='UCtGNlPxqPtkqjW24AUkkxWQ';
for(mode of ['empty','multiple','unverified']){
  assert.equal((await callback(state)).status,403);
  assert.equal(db.prepare("SELECT count(*) n FROM vault WHERE name='rtl_youtube'").get().n,0);
}
mode='legacy';
assert.equal((await callback(state)).status,303);
mode='normal';
items=[{snippet:{title:'New film'},contentDetails:{videoId:'exists'}}];
await rtlTick(env);assert.equal(status(),'review');assert.equal(uploads,0);
items=[];db.exec("UPDATE rtl_jobs SET status='queued',video_id=NULL");
await Promise.all([rtlTick(env),rtlTick(env)]);assert.equal(uploads,1);assert.equal(status(),'checking');
await rtlTick(env);assert.equal(status(),'public');await rtlTick(env);assert.equal(uploads,1);
console.log('OAuth, channel mismatch, duplicate, concurrency and public verification passed');