import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
const id='UC0123456789012345678901',handle='@QuantumCybersecurity',slug='qcy-2026-12-30-video-demo',vid='AbC123DeFgH',title='Defensive incident analysis: test only';
const media=new Uint8Array(15000);media.set(new TextEncoder().encode('ftyp'),4);
const thumb=new Uint8Array(1500);thumb.set([255,216]);
const hex=async b=>Buffer.from(await crypto.subtle.digest('SHA-256',b)).toString('hex');
const idx=new TextEncoder().encode(JSON.stringify({slug,channel_id:id,size:media.length,sha256:await hex(media),parts:[{name:'part-000.bin',size:media.length,sha256:await hex(media)}]}));
const manifest={slug,channel_id:id,handle,format:'video',title,description:'Defensive analysis with verified source and clearly marked synthetic simulation. '.repeat(3),tags:['incident response'],made_for_kids:false,altered_or_synthetic_content:false,sha256:await hex(media),thumbnail_sha256:await hex(thumb),index_sha256:await hex(idx),media_commit:'a'.repeat(40),size:media.length};
const base=await fs.readFile(new URL('../acnemedicine/cloudflare/worker.mjs',import.meta.url),'utf8');
const enrollment=(await fs.readFile(new URL('../acnemedicine/cloudflare/quantum-route.mjs',import.meta.url),'utf8')).replace(/const QCY_ID='[^']+';/,"const QCY_ID='"+id+"';").replace(/const QCY_HANDLE='[^']+';/,"const QCY_HANDLE='"+handle+"';");
const queue=await fs.readFile(new URL('../acnemedicine/cloudflare/quantum-queue.mjs',import.meta.url),'utf8');
const w=await import('data:text/javascript;base64,'+Buffer.from([base,enrollment,queue].join('\n')).toString('base64'));
const original=globalThis.fetch;
async function run({channelTitle='Post-Quantum Cybersecurity Experts',liveHandle=handle,manifestHandle=handle,wrong=false,corrupt=false,duplicate=false,sendError=false,badManifest=false,thumbnailFail=false}={}){
  let rec={slug,title,status:'queued',video_id:null,note:null,manifest:JSON.stringify(badManifest?{...manifest,channel_id:'wrong'}:{...manifest,handle:manifestHandle})},sends=0,thumbs=0;
  const env={VAULT_KEY:Buffer.from(crypto.getRandomValues(new Uint8Array(32))).toString('base64url')};
  const records=new Map([['config',await w.seal(env,{client_id:'demo',client_secret:'demo'})],['quantum_cybersecurity_youtube',await w.seal(env,{channel:id,refresh_token:'demo-quantum'})],['covalenta_youtube',await w.seal(env,{channel:'other',refresh_token:'unchanged'})]]);
  const other=records.get('covalenta_youtube');
  env.DB={prepare(sql){return {bind(...args){return {
    async first(){if(sql.includes('FROM vault'))return records.has(args[0])?{value:records.get(args[0])}:null;assert.match(sql,/FROM quantum_release/);return ['queued','checking'].includes(rec.status)?{...rec}:null;},
    async run(){assert.match(sql,/UPDATE quantum_release/);const status=sql.match(/SET status='([^']+)'/)[1],accepted=sql.endsWith('status=?')?rec.status===args.at(-1):rec.status===sql.match(/AND status='([^']+)'/)[1];
    if(!accepted)return {meta:{changes:0}};assert.equal(sql.endsWith('status=?')?args.at(-2):args.at(-1),slug);rec.status=status;if(sql.includes('video_id=?'))rec.video_id=args[0];rec.note=sql.includes('note=?')?args[0]:sql.match(/note='([^']+)'/)?.[1];return {meta:{changes:1}};}
  }}}}};
  let r2;env.MEDIA={async createMultipartUpload(key){assert.match(key,/^quantum-cybersecurity\/verified\//);const chunks=[];return {async uploadPart(i,bytes){chunks.push(new Uint8Array(bytes));return {partNumber:i,etag:'demo'};},async complete(){r2=Buffer.concat(chunks);return {size:r2.length};},async abort(){r2=null;}};},async get(){return {size:r2.length,body:new Response(r2).body};}};
  globalThis.fetch=async(url,opts={})=>{
    const u=new URL(url),path=u.pathname;
    if(u.hostname==='oauth2.googleapis.com'){assert.equal(new URLSearchParams(opts.body).get('refresh_token'),'demo-quantum');return Response.json({access_token:'demo-access',scope:'https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly'});}
    if(u.hostname==='raw.githubusercontent.com'){assert.equal(opts.headers,undefined);assert.match(path,/\/quantum-cybersecurity\/2026-12-30\/worker\//);return new Response(path.endsWith('index.json')?idx:path.endsWith('thumbnail.jpg')?thumb:corrupt?new Uint8Array(media.length):media);}
    assert.equal(u.hostname,'www.googleapis.com');
    if(path.endsWith('/channels'))return Response.json({items:[{id:wrong?'different':id,snippet:{title:channelTitle,customUrl:liveHandle},contentDetails:{relatedPlaylists:{uploads:'demo'}}}]});
    if(path.endsWith('/playlistItems'))return Response.json({items:duplicate?[{snippet:{title},contentDetails:{videoId:vid}}]:[]});
    if(path.endsWith('/videos')&&opts.method==='POST'){sends++;assert.equal(JSON.parse(opts.body).snippet.title,title);assert.equal(JSON.parse(opts.body).status.privacyStatus,'public');return new Response(null,{status:200,headers:{location:'https://www.googleapis.com/session/demo'}});}
    if(path==='/session/demo'){assert.equal(await hex(await new Response(opts.body).arrayBuffer()),manifest.sha256);if(sendError)return new Response(null,{status:500});return Response.json({id:vid,snippet:{channelId:id}});}
    if(path.endsWith('/videos'))return Response.json({items:[{id:vid,snippet:{channelId:id,title},status:{uploadStatus:'processed',privacyStatus:'public'}}]});
    if(path.endsWith('/thumbnails/set')){thumbs++;return thumbnailFail?new Response(null,{status:403}):Response.json({items:[]});}
    throw Error('unexpected');
  };
  try{await w.qcyTick(env);await w.qcyTick(env);assert.equal(records.get('covalenta_youtube'),other);return {rec,sends,thumbs};}finally{globalThis.fetch=original;}
}
test('exact pinned asset and publication identity; one send and public receipt',async()=>{const r=await run();assert.equal(r.rec.status,'public');assert.equal(r.sends,1);assert.equal(r.rec.video_id,vid);assert.equal(r.thumbs,1);});
test('wrong account, corrupt media or bad manifest stop before send',async()=>{for(const p of [{wrong:true},{corrupt:true},{badManifest:true}]){const r=await run(p);assert.equal(r.rec.status,'review');assert.equal(r.sends,0);}});
test('adopt duplicate, block ambiguous send, record thumbnail refusal without reupload',async()=>{let r=await run({duplicate:true});assert.equal(r.rec.status,'public');assert.equal(r.sends,0);r=await run({sendError:true});assert.equal(r.rec.status,'review');assert.equal(r.sends,1);r=await run({thumbnailFail:true});assert.equal(r.rec.status,'public');assert.match(r.rec.note,/thumbnail needs review/);});
test('the former channel name no longer matches and stops before send',async()=>{const r=await run({channelTitle:'Quantum Cybersecurity'});assert.equal(r.rec.status,'review');assert.match(r.rec.note,/blocked at grant/);assert.equal(r.sends,0);});
test('production identity is pinned to the exact channel ID, title and handle',async()=>{const source=await fs.readFile(new URL('../acnemedicine/cloudflare/quantum-route.mjs',import.meta.url),'utf8');for(const [name,value] of [['ID','UCSHzx2UADFeezlB2h3HKuyg'],['TITLE','Post-Quantum Cybersecurity Experts'],['HANDLE','@postquantumcybersecurity']])assert.equal(source.split('const QCY_'+name+"='"+value+"';").length,2);});
test('a former handle in the manifest or on the channel stops before send',async()=>{let r=await run({manifestHandle:'@QuantumCybersecurityHQ'});assert.equal(r.rec.status,'review');assert.match(r.rec.note,/blocked at manifest/);assert.equal(r.sends,0);r=await run({liveHandle:'@QuantumCybersecurityHQ'});assert.equal(r.rec.status,'review');assert.match(r.rec.note,/blocked at grant/);assert.equal(r.sends,0);});
