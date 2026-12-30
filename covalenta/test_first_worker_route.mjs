import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
const base=(await Promise.all(['worker.mjs','covalenta-route.mjs','covalenta-first-release.mjs'].map(p=>fs.readFile(new URL('../acnemedicine/cloudflare/'+p,import.meta.url),'utf8')))).join('\n');
const media=new Uint8Array(15000); media.set(new TextEncoder().encode('ftyp'),4);
const thumb=new Uint8Array(15000); thumb.set([255,216]);
const hex=async b=>Buffer.from(await crypto.subtle.digest('SHA-256',b)).toString('hex');
const index=new TextEncoder().encode(JSON.stringify({slug:'cov-2026-12-30-video',channel_id:'UCDzutTIwngH6L7mmPuYSjPA',size:media.length,sha256:await hex(media),parts:[{name:'part-000.bin',size:media.length,sha256:await hex(media)}]}));
const source=base.replace('fc422de797cdef31c16b90d7540a34d1abc5a83fffd4b05047b5d6d8ef2d827a',await hex(index)).replace('752ca1098caeed154e4caf94f464a8ac9e7410e2dd93947477a977dfb23a95de',await hex(media)).replace('1832aab52fb8b7be7a8cc0f857cff98b94dd90768704af110b160a35c90a0b78',await hex(thumb));
const w=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const id='UCDzutTIwngH6L7mmPuYSjPA',vid='AbC123DeFgH',slug='cov-2026-12-30-video',title='How to Price a Job: A Simple Guide for Contractors',scope='https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly';
const original=globalThis.fetch;
async function run({wrong=false,badHash=false,duplicate=false,sendError=false}={}){
  let rec={slug,status:'queued',video_id:null,note:null},sends=0,thumbs=0,tokenRequests=0;
  const env={VAULT_KEY:Buffer.from(crypto.getRandomValues(new Uint8Array(32))).toString('base64url')};
  const map=new Map([
    ['config',await w.seal(env,{client_id:'demo-registered',client_secret:'demo-secret'})],
    ['covalenta_youtube',await w.seal(env,{channel:id,refresh_token:'demo-refresh'})],
    ['youtube',await w.seal(env,{channel:'other',refresh_token:'unchanged'})]
  ]);
  const other=map.get('youtube');
  env.DB={prepare(sql){return {bind(...args){return {
    async first(){if(sql.includes('FROM vault'))return map.has(args[0])?{value:map.get(args[0])}:null;assert.equal(args[0],slug);return {...rec};},
    async run(){assert.match(sql,/UPDATE covalenta_first_release/);assert.equal(sql.endsWith('status=?')?args.at(-2):args.at(-1),slug);
      const status=sql.match(/SET status='([^']+)'/)[1];const accepted=sql.includes("status IN ('queued','sending')")?['queued','sending'].includes(rec.status):rec.status===(sql.endsWith('status=?')?args.at(-1):sql.match(/AND status='([^']+)'/)[1]);
      if(!accepted)return {meta:{changes:0}};rec.status=status;
      if(sql.includes('video_id=?'))rec.video_id=args[0];
      rec.note=sql.includes('note=?')?args[0]:sql.match(/note='([^']+)'/)?.[1];
      return {meta:{changes:1}};}}}}}};
  let r2;
  env.MEDIA={async createMultipartUpload(){const chunks=[];return {async uploadPart(i,bytes){chunks.push(new Uint8Array(bytes));return {partNumber:i,etag:'test'};},async complete(){r2=Buffer.concat(chunks);return {size:r2.length};},async abort(){r2=null;}};},async get(){return {size:r2.length,body:new Response(r2).body};}};
  globalThis.fetch=async (url,opt={})=>{
    const u=new URL(url);let path=u.pathname;
    if(u.hostname==='oauth2.googleapis.com'){tokenRequests++;assert.equal(new URLSearchParams(opt.body).get('refresh_token'),'demo-refresh');return Response.json({access_token:'mock-access',scope});}
    if(u.hostname==='raw.githubusercontent.com'){
      assert.equal(opt.headers,undefined); const b=path.endsWith('index.json')?index:path.endsWith('.bin')?(badHash?new Uint8Array(media.length):media):thumb;
      return new Response(b);
    }
    assert.equal(u.hostname,'www.googleapis.com');
    if(path.endsWith('/channels'))return Response.json({items:[{id:wrong?'UCwrong':id,snippet:{customUrl:'@CovalentaGlobal'},contentDetails:{relatedPlaylists:{uploads:'UPLOADS'}}}]});
    if(path.endsWith('/playlistItems'))return Response.json({items:duplicate?[{snippet:{title},contentDetails:{videoId:vid}}]:[]});
    if(path.endsWith('/videos')&&opt.method==='POST'){sends++;assert.equal(JSON.parse(opt.body).snippet.title,title);assert.equal(JSON.parse(opt.body).status.privacyStatus,'public');return new Response(null,{status:200,headers:{location:'https://www.googleapis.com/session/test'}});}
    if(path==='/session/test'){assert.equal(await hex(await new Response(opt.body).arrayBuffer()),await hex(media));if(sendError)return new Response(null,{status:500});return Response.json({id:vid,snippet:{channelId:id}});}
    if(path.endsWith('/videos'))return Response.json({items:[{id:vid,snippet:{channelId:id,title},status:{uploadStatus:'processed',privacyStatus:'public'}}]});
    if(path.endsWith('/thumbnails/set')){thumbs++;return Response.json({items:[]});}
    throw Error('unexpected API');
  };
  try{await w.covFirstTick(env);await w.covFirstTick(env);assert.equal(map.get('youtube'),other);return {rec,sends,thumbs,tokenRequests};}finally{globalThis.fetch=original;}
}
test('first release verifies correct grant, exact media and public receipt; no repeat',async()=>{const r=await run();assert.equal(r.rec.status,'public');assert.equal(r.rec.video_id,vid);assert.equal(r.sends,1);assert.equal(r.thumbs,1);});
test('wrong channel and wrong media digest block before upload',async()=>{for(const opts of [{wrong:true},{badHash:true}]){const r=await run(opts);assert.equal(r.rec.status,'review');assert.equal(r.sends,0);}});
test('existing title is adopted and ambiguous send never repeats',async()=>{let r=await run({duplicate:true});assert.equal(r.rec.status,'public');assert.equal(r.sends,0);r=await run({sendError:true});assert.equal(r.rec.status,'review');assert.equal(r.sends,1);});
