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
