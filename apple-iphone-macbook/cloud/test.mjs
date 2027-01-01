import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {Miniflare} from 'miniflare';
const source=fs.readFileSync(new URL('./worker.js',import.meta.url),'utf8');
const api=await import('data:text/javascript;base64,'+Buffer.from(source+'\nexport {aipManifest,aipIdentity,aipReadRange,aipSendBounded,aipInventory,aipResource};').toString('base64'));
const ch='UCsBPaRwzqx6znY7SmYh9ytw';
const m={slug:'aip-2027-01-01-short-cool-macbook',title:'Keep your MacBook cool',description:'Researched Apple support guidance with source attribution. '.repeat(3),channel_id:ch,handle:'@iPhoneMacBookExplained',format:'short',tags:['MacBook'],made_for_kids:false,altered_or_synthetic_content:false,sha256:'a'.repeat(64),index_sha256:'b'.repeat(64),thumbnail_sha256:'c'.repeat(64),media_commit:'d'.repeat(40),size:10};
const row=x=>({slug:x.slug,title:x.title,manifest:JSON.stringify(x)});
test('exact manifest and science-technology category',()=>{assert.deepEqual(api.aipManifest(row(m)),m);assert.equal(api.aipResource(m).snippet.categoryId,'28');});
for(const [k,v] of Object.entries({channel_id:'UC2HMpfKpxwerdzoHlSogi5g',handle:'@weareallanimalsTV',format:'live',made_for_kids:true,size:600*1024*1024,sha256:'invalid'}))test('reject manifest '+k,()=>assert.throws(()=>api.aipManifest(row({...m,[k]:v})),/manifest-invalid/));
test('exact identity required',async()=>{let real=globalThis.fetch;try{globalThis.fetch=async()=>Response.json({items:[{id:ch,snippet:{title:'Apple iPhone MacBook',customUrl:'@iPhoneMacBookExplained'},contentDetails:{relatedPlaylists:{uploads:'UPLOADS'}}}]});assert.equal(await api.aipIdentity('fixture'),'UPLOADS');globalThis.fetch=async()=>Response.json({items:[{id:'other'}]});await assert.rejects(api.aipIdentity('fixture'),/No grant saved/);}finally{globalThis.fetch=real;}});
test('inventory rejects a different description',async()=>{const real=globalThis.fetch;let n=0;try{globalThis.fetch=async()=>Response.json(n++?{items:[{id:'abcdefghijk',snippet:{channelId:ch,title:m.title,description:'other'}}]}:{items:[{snippet:{title:m.title},contentDetails:{videoId:'abcdefghijk'}}]});await assert.rejects(api.aipInventory({}, {},'UPLOADS',m),/inventory-match-unverified/);}finally{globalThis.fetch=real;}});
test('changed media rejected',async()=>{await assert.rejects(api.aipReadRange({MEDIA:{get:async()=>({body:true,size:10,etag:'changed',version:'v'})}},m,{key:'x',etag:'old',version:'v'},0,10),/object-changed/);});
test('uncertain send returns for same-session reconciliation',async()=>{const real=globalThis.fetch;try{globalThis.fetch=async()=>{throw Error('network')};const env={MEDIA:{get:async()=>({body:true,size:10,etag:'e',version:'v',arrayBuffer:async()=>new ArrayBuffer(10)})}};assert.equal(await api.aipSendBounded(env,{},m,{key:'x',etag:'e',version:'v'},new URL('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&upload_id=fixture'),async()=>{},Date.now()+1000,false),null);}finally{globalThis.fetch=real;}});
test('native runtime landing route, host, method and prior channel preservation',async()=>{
 const mf=new Miniflare({workers:[{config:{name:'apple-fixture',compatibilityDate:'2026-11-04',manifest:{mainModule:'worker.js',modules:{'worker.js':{type:'esm',contents:source}}},env:{DB:{type:'d1',databaseId:'fixture-database'},VAULT_KEY:{type:'text',value:Buffer.alloc(32,1).toString('base64url')},ADMIN_TOKEN:{type:'text',value:'synthetic-fixture'}}}}]});
 try{const db=await mf.getD1Database('DB');await db.exec('CREATE TABLE vault(name TEXT PRIMARY KEY,value TEXT)');
 let r=await mf.dispatchFetch('https://acne-youtube-automation.ramatladi-mphela.workers.dev/apple-iphone-macbook');assert.equal(r.status,200);const html=await r.text();assert.match(html,/@iPhoneMacBookExplained/);assert.match(html,/Continue with Google/);
 r=await mf.dispatchFetch('https://wrong.invalid/apple-iphone-macbook');assert.equal(r.status,403);
 r=await mf.dispatchFetch('https://acne-youtube-automation.ramatladi-mphela.workers.dev/apple-iphone-macbook',{method:'POST'});assert.equal(r.status,405);
 r=await mf.dispatchFetch('https://acne-youtube-automation.ramatladi-mphela.workers.dev/we-are-all-animals');assert.match(await r.text(),/@weareallanimalsTV/);
 }finally{await mf.dispose();}
});
