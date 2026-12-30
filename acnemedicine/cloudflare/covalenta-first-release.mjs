// Owner-approved, exact one-time Covalenta landscape. Never reads another channel's grant.
const COV_FIRST = {"handle":"@CovalentaGlobal","slot_sast":"2026-12-30 19:30","format":"video","slug":"cov-2026-12-30-video","title":"How to Price a Job: A Simple Guide for Contractors","description":"How to price a job as a contractor or service professional: count your real labor hours, add materials and waste, cover your overhead, allow for the unknown, add profit, and check the job afterwards.\n\nChapters\n0:00 Intro\n0:21 1. Labor\n0:49 2. Materials\n1:01 3. Overhead\n1:43 4. Profit\n2:01 5. The unknown\n2:16 6. Check the market\n2:28 7. Send it clearly\n2:40 8. Learn from every job\n2:53 Quick recap\n\nMore advice, and licensed professionals: https://covalenta.com\n\nFull narration\nYou worked hard all month, and there is still not much left in the bank. Often the problem is not the work. It is the price. Here is a simple way to build one.\n\nEvery price has the same building blocks. Your labor. Your materials. Your overhead, which is the cost of being in business. And your profit. Miss one, and you pay for it yourself.\n\nStart with labor, and count every hour, not only the hours on the tools. Add the drive there and back. Add the trip to the store. Add the setup, and the clean-up. Those hours are real, so they belong in the price.\n\nThen use what an hour really costs you. If you have a team, that is more than the wage. There are payroll taxes, workers' compensation, and paid time off. And if you work alone, pay yourself a wage too. Your time is not free.\n\nNext, materials. List everything, even the small things. Allow for waste, because tiles break, and boards get cut. Include delivery. And check today's prices, because last year's number can hurt you.\n\nNow overhead. These are the bills that arrive even when you have no work. Your phone. Your business insurance. Your vehicle. Your software and your advertising. No single customer sees them, but every job has to help pay for them.\n\nHere is one simple way to spread it out. Add up a normal month of overhead. Count the hours you can really bill in that month. Divide the first number by the second. That is what each hour of work has to carry.\n\nBe honest about those billable hours. Estimates, phone calls and paperwork all take time that nobody pays for. If you count a full week, when you can only bill part of it, every job will be priced too low.\n\nThen add profit. It is not your wage. It is what lets you replace a tool, survive a slow month, and grow. And watch the math. Say a job costs you one thousand dollars, and you add twenty percent. The price is twelve hundred. But two hundred out of twelve hundred is only about seventeen percent.\n\nWhat about the unknown? Old houses hide things. So write down what you assumed, and what happens if it is wrong. A good answer to a customer is, I'll stop, show you, and give you a price first. Be careful with, it should be fine.\n\nNow look at what others charge in your area, but do not simply copy them. You do not know their costs, or if they are making any money. If your price is higher, be ready to show what the customer gets for it.\n\nWhen you send the price, make it easy to say yes. Say exactly what is included. Say what is not. Give a date when the price expires. And say how, and when, you want to be paid.\n\nAnd here is the habit that makes you better at this. After each job, compare the hours you guessed with the hours you worked. In this example, the job ran over. Do it every time, and your next price will be closer to the truth.\n\nSo, count every hour. List every material. Spread out your overhead. Then add your profit, and write it all down clearly.\n\nFor more practical advice, subscribe, or visit covalenta.com.\n\nThis is general guidance, not professional advice. Rules and requirements vary by area.\n\nCovalenta: one request, one fixed price, one licensed professional. Subscribe: https://www.youtube.com/@CovalentaGlobal\n\n#HowToPriceAJob #ContractorPricing #HowToEstimateAJob #Covalenta","tags":["how to price a job","contractor pricing","how to estimate a job","pricing for contractors","overhead and profit","small business pricing","how to bid a job","Covalenta","hiring tips","home improvement tips"],"category_id":"26","default_language":"en","audio_language":"en","made_for_kids":false,"paid_promotion":false,"altered_or_synthetic_content":false,"media_url":"https://github.com/ramatladi/videosyndication/releases/download/covalenta-2026-12-30/cov-2026-12-30-video.mp4","sha256":"752ca1098caeed154e4caf94f464a8ac9e7410e2dd93947477a977dfb23a95de","thumbnail_url":"https://github.com/ramatladi/videosyndication/releases/download/covalenta-2026-12-30/cov-2026-12-30-video.jpg","thumbnail_sha256":"1832aab52fb8b7be7a8cc0f857cff98b94dd90768704af110b160a35c90a0b78","seconds":188.3,"speech_error_rate":0.021,"status":"ready"};
const COV_FIRST_ID=COV_FIRST.slug;
const covFirstSQL=(env,sql,...args)=>env.DB.prepare(sql).bind(...args);
async function covFirstMedia(url,sha,limit,type){
  // The approved manifest pins the bytes. No credentials leave this Worker for GitHub.
  const res=await fetch(url,{redirect:'follow',signal:AbortSignal.timeout(90000)});
  if(!res.ok)throw Error('asset-download');
  const len=Number(res.headers.get('content-length'));
  if(!Number.isSafeInteger(len)||len<10000||len>limit){await res.body?.cancel();throw Error('asset-length');}
  const bytes=await res.arrayBuffer();
  if(bytes.byteLength!==len||hexOf(await crypto.subtle.digest('SHA-256',bytes))!==sha)throw Error('asset-hash');
  if(type==='video'&&new TextDecoder().decode(new Uint8Array(bytes,4,4))!=='ftyp')throw Error('asset-format');
  if(type==='thumbnail'&&(new Uint8Array(bytes,0,2)[0]!==255||new Uint8Array(bytes,0,2)[1]!==216))throw Error('asset-format');
  return bytes;
}
async function covFirstAccess(env){
  const grant=await readVault(env,COV_GRANT), c=await readVault(env,'config');
  if(grant?.channel!==COV_ID||!c?.client_id||!c?.client_secret)throw Error('grant');
  const t=await google('https://oauth2.googleapis.com/token',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({...c,grant_type:'refresh_token',refresh_token:grant.refresh_token})});
  if(typeof t.access_token!=='string'||!SCOPES.every(s=>t.scope?.split(' ').includes(s)))throw Error('scope');
  // Both the permanent ID and current handle must match, no other grant accepted.
  const auth={Authorization:'Bearer '+t.access_token};
  const d=await google('https://www.googleapis.com/youtube/v3/channels?part=id,snippet,contentDetails&mine=true',{headers:auth});
  const ch=d.items?.[0];
  if(d.items?.length!==1||d.nextPageToken||ch?.id!==COV_ID||ch.snippet?.customUrl?.toLowerCase()!==COV_HANDLE.toLowerCase()||!ch.contentDetails?.relatedPlaylists?.uploads)throw Error('identity');
  return {auth,uploads:ch.contentDetails.relatedPlaylists.uploads};
}
async function covFirstCheck(env,auth,vid){
  const q=(sql,...args)=>covFirstSQL(env,sql,...args);
  const out=await google('https://www.googleapis.com/youtube/v3/videos?part=snippet,status&id='+encodeURIComponent(vid),{headers:auth});
  const v=out.items?.[0];
  if(!v||v.id!==vid||v.snippet?.channelId!==COV_ID||v.snippet?.title!==COV_FIRST.title)throw Error('receipt-identity');
  if(v.status?.uploadStatus==='uploaded'&&v.status?.privacyStatus==='public')return;
  if(v.status?.uploadStatus!=='processed'||v.status?.privacyStatus!=='public'){await q("UPDATE covalenta_first_release SET status='review',note='video not public and processed',updated=? WHERE slug=? AND status='checking'",Date.now(),COV_FIRST_ID).run();return;}
  // Claim the thumbnail step atomically; no duplicate upload even if invocations overlap.
  const mark=await q("UPDATE covalenta_first_release SET status='thumbnail',note='public and processed; thumbnail pending',updated=? WHERE slug=? AND status='checking'",Date.now(),COV_FIRST_ID).run();
  if(mark.meta.changes!==1)return;
  let note='public and processed; thumbnail done';
  try{
    const img=await covFirstMedia(COV_FIRST.thumbnail_url,COV_FIRST.thumbnail_sha256,2*1024*1024,'thumbnail');
    await google('https://www.googleapis.com/upload/youtube/v3/thumbnails/set?uploadType=media&videoId='+encodeURIComponent(vid),{method:'POST',headers:{...auth,'Content-Type':'image/jpeg'},body:img});
  }catch{note='public and processed; thumbnail needs review';}
  await q("UPDATE covalenta_first_release SET status='public',note=?,updated=? WHERE slug=? AND status='thumbnail'",note,Date.now(),COV_FIRST_ID).run();
}
export async function covFirstTick(env){
  const q=(sql,...args)=>covFirstSQL(env,sql,...args);
  const row=await q('SELECT slug,status,video_id FROM covalenta_first_release WHERE slug=?',COV_FIRST_ID).first();
  if(!row||!['queued','checking'].includes(row.status))return;
  let stage='grant';
  try{
    const {auth,uploads}=await covFirstAccess(env);
    if(row.status==='checking'){stage='receipt';await covFirstCheck(env,auth,row.video_id);return;}
    stage='inventory';
    const list=await google('https://www.googleapis.com/youtube/v3/playlistItems?part=snippet,contentDetails&maxResults=50&playlistId='+encodeURIComponent(uploads),{headers:auth});
    if(!Array.isArray(list.items))throw Error('inventory');
    const matching=list.items.filter(v=>v.snippet?.title===COV_FIRST.title);
    if(matching.length){
      const vid=matching[0]?.contentDetails?.videoId;
      if(matching.length!==1||!/^[A-Za-z0-9_-]{11}$/.test(vid||''))throw Error('duplicate-review');
      const a=await q("UPDATE covalenta_first_release SET status='checking',video_id=?,note='existing exact title; adopted, not re-uploaded',updated=? WHERE slug=? AND status='queued'",vid,Date.now(),COV_FIRST_ID).run();
      if(a.meta.changes===1){stage='receipt';await covFirstCheck(env,auth,vid);}return;
    }
    // The public release is already quality-gated; verify its exact SHA-256 before any upload.
    stage='asset';const bytes=await covFirstMedia(COV_FIRST.media_url,COV_FIRST.sha256,64*1024*1024,'video');
    const claim=await q("UPDATE covalenta_first_release SET status='sending',note='claimed before upload',updated=? WHERE slug=? AND status='queued'",Date.now(),COV_FIRST_ID).run();
    if(claim.meta.changes!==1)return;
    stage='send';
    const resource={snippet:{title:COV_FIRST.title,description:COV_FIRST.description,tags:COV_FIRST.tags,categoryId:COV_FIRST.category_id,defaultLanguage:COV_FIRST.default_language,defaultAudioLanguage:COV_FIRST.audio_language},status:{privacyStatus:'public',selfDeclaredMadeForKids:false,containsSyntheticMedia:false}};
    const init=await fetch('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',{method:'POST',headers:{...auth,'Content-Type':'application/json','X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':String(bytes.byteLength)},body:JSON.stringify(resource),redirect:'manual',signal:AbortSignal.timeout(30000)});
    const dest=new URL(init.headers.get('location')||'https://invalid');
    if(!init.ok||dest.origin!=='https://www.googleapis.com')throw Error('upload-init');
    const result=await google(dest.href,{method:'PUT',headers:{...auth,'Content-Type':'video/mp4','Content-Length':String(bytes.byteLength)},body:bytes,signal:AbortSignal.timeout(180000)});
    const vid=result.id;
    if(!/^[A-Za-z0-9_-]{11}$/.test(vid||'')||(result.snippet?.channelId&&result.snippet.channelId!==COV_ID))throw Error('upload-result');
    await q("UPDATE covalenta_first_release SET status='checking',video_id=?,note='uploaded; processing check pending',updated=? WHERE slug=? AND status='sending'",vid,Date.now(),COV_FIRST_ID).run();
    stage='receipt';await covFirstCheck(env,auth,vid);
  }catch{
    // No repeat after an ambiguous send; browser/Studio review required before retry.
    if(stage==='receipt')return;
    await q("UPDATE covalenta_first_release SET status='review',note=?,updated=? WHERE slug=? AND status IN ('queued','sending')",'blocked at '+stage,Date.now(),COV_FIRST_ID).run();
  }
}
