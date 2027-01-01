import os,json,pathlib,subprocess,hashlib,base64,urllib.request,urllib.error
P='apple-iphone-macbook/2027-01-01/worker/aip-2027-01-01-short-cool-macbook';src=pathlib.Path(P);out=pathlib.Path('silent-preview');out.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def run(a):subprocess.run(list(map(str,a)),check=True,stdout=subprocess.DEVNULL)
meta=json.loads((src/'metadata.json').read_text());idx=json.loads((src/'index.json').read_text())
# Source artifacts must be the original exact, unapproved narrated master.
assert idx['sha256']=='93ae43f6eed0b4d6141166b061e77296f9b5e1ceaaf723b384207a862a90d501'
original=out/'original.mp4'
with original.open('wb') as f:
 for part in idx['parts']:
  b=(src/part['name']).read_bytes();assert hashlib.sha256(b).hexdigest()==part['sha256'];f.write(b)
assert sha(original)==idx['sha256']
silent=out/'preview.mp4'
run(['ffmpeg','-y','-v','error','-i',original,'-map','0:v:0','-c:v','copy','-an','-sn','-dn','-movflags','+faststart',silent])
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(silent)]))
assert len(probe['streams'])==1 and probe['streams'][0]['codec_type']=='video'
assert probe['streams'][0]['width']==1080 and probe['streams'][0]['height']==1920
assert abs(float(probe['format']['duration'])-44)<.05
run(['ffmpeg','-y','-v','error','-i',silent,'-f','null','-'])
def framehash(p):
 raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:v:0','-f','framemd5','-']).decode()
 return [line.split(',')[-1].strip() for line in raw.splitlines() if line and not line.startswith('#')]
a=framehash(original);b=framehash(silent);assert len(a)==1320 and a==b
frames_digest=hashlib.sha256(('\n'.join(b)).encode()).hexdigest()
meta['description']=meta['description'].replace('Original explanatory script and editing. AI-generated narration and original instrumental score created with Sound.','Original caption-led explanatory script and editing. This version is silent: no narration or music.')
meta['sha256']=sha(silent);meta['size']=silent.stat().st_size
parts=[];data=silent.read_bytes();partsize=8*1024*1024
for i,offset in enumerate(range(0,len(data),partsize)):
 raw=data[offset:offset+partsize];name=f'part-{i:03}.bin';(out/name).write_bytes(raw);parts.append(dict(name=name,size=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
idx.update(size=len(data),sha256=sha(silent),parts=parts)
(out/'index.json').write_text(json.dumps(idx,separators=(',',':')));meta['index_sha256']=sha(out/'index.json')
(out/'metadata.json').write_text(json.dumps(meta,indent=2))
review=dict(status='PREVIEW_ONLY_FORMAT_APPROVAL_REQUIRED',sha256=sha(silent),original_master_sha256=sha(original),audio_streams=0,music_present=False,speech_present=False,perceptual_audio_review='N/A: no audio track',full_decode='pass',video_frames=1320,decoded_video_frames_identical_to_original=True,video_frame_sequence_sha256=frames_digest,dimensions=[1080,1920],duration_seconds=44,visual_evidence='independent-review2.json visual0..visual10; every decoded video frame is identical to the previously reviewed master',owner_silent_format_consent=False)
(out/'silent-review.json').write_text(json.dumps(review,indent=2))
headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Accept':'application/vnd.github+json'};repo=os.environ['GITHUB_REPOSITORY'];branch=os.environ['GITHUB_REF_NAME']
def api(path,body=None,method='POST'):
 r=urllib.request.Request('https://api.github.com/repos/'+repo+path,headers=headers,method='GET' if body is None else method,data=None if body is None else json.dumps(body).encode())
 with urllib.request.urlopen(r,timeout=120) as f:return json.load(f)
entries=[]
for name in ['preview.mp4','index.json','metadata.json','silent-review.json']+[p['name'] for p in parts]:
 p=out/name;blob=api('/git/blobs',dict(content=base64.b64encode(p.read_bytes()).decode(),encoding='base64'))['sha'];entries.append(dict(path=P+'/'+name,mode='100644',type='blob',sha=blob))
for attempt in range(3):
 ref=api('/git/ref/heads/'+branch)['object']['sha'];treebase=api('/git/commits/'+ref)['tree']['sha'];tree=api('/git/trees',dict(base_tree=treebase,tree=entries))['sha'];commit=api('/git/commits',dict(message='Silent caption-led Apple launch preview; requires owner format choice, not publication approval [skip ci]',tree=tree,parents=[ref]))['sha']
 print(json.dumps(dict(preview_commit=commit,sha256=sha(silent),size=silent.stat().st_size,frames=1320,audio_streams=0,status='preview only; not published')),flush=True)
 try:
  api('/git/refs/heads/'+branch,dict(sha=commit,force=False),method='PATCH');break
 except urllib.error.HTTPError as e:
  if e.code!=422 or attempt==2:raise
