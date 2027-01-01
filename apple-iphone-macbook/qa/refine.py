import os,json,pathlib,subprocess,hashlib,base64,urllib.request,urllib.error
M='09a52a5ac9cf1d6f3e14fe21a9b308c6ee7cffaf';P='apple-iphone-macbook/2027-01-01/worker/aip-2027-01-01-short-cool-macbook'
src=pathlib.Path(P);out=pathlib.Path('apple-review-prep');out.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def run(a):subprocess.run(list(map(str,a)),check=True,stdout=subprocess.DEVNULL)
meta=json.loads((src/'metadata.json').read_text());tech=json.loads((src/'technical.json').read_text());idx=json.loads((src/'index.json').read_text())
assert sha(src/'final-audio.m4a')==tech['review_files']['final-audio.m4a']['sha256']
master=out/'master.mp4'
with master.open('wb') as f:
 for part in idx['parts']:
  b=(src/part['name']).read_bytes();assert hashlib.sha256(b).hexdigest()==part['sha256'];f.write(b)
assert sha(master)==meta['sha256']
words=json.loads((src/'asr.json').read_text());files={};windows=[(0,11.5),(10.5,22.5),(21.5,33.5),(32.5,44)]
for i,(start,end) in enumerate(windows):
 p=out/f'audio-{i}.wav';run(['ffmpeg','-y','-v','error','-i',src/'final-audio.m4a','-ss',start,'-t',end-start,'-c:a','pcm_s24le',p])
 files[p.name]=dict(sha256=sha(p),size=p.stat().st_size,interval=[start,end],expected_words=[w for w in words if w['end']>start and w['start']<end])
for t in range(44):
 p=out/f'frame-{t:02}.jpg';run(['ffmpeg','-y','-v','error','-ss',t+.1,'-i',master,'-frames:v','1','-vf','scale=540:960','-q:v','3',p]);files[p.name]=dict(sha256=sha(p),size=p.stat().st_size,at=t+.1)
freeze=subprocess.run(['ffmpeg','-hide_banner','-i',str(master),'-vf','freezedetect=n=-60dB:d=2','-an','-f','null','-'],capture_output=True,text=True)
assert freeze.returncode==0
(out/'freeze-log.txt').write_text('\n'.join(x for x in freeze.stderr.splitlines() if 'freeze_' in x))
index=dict(master_sha256=meta['sha256'],master_commit=M,final_audio_sha256=tech['review_files']['final-audio.m4a']['sha256'],process='Decoded the actual final AAC into PCM24 WAV windows; soundtrack unchanged, overlapping intervals cover 0-44 seconds. Frames decoded from exact master at every second +0.1.',files=files)
(out/'index.json').write_text(json.dumps(index,indent=2))
headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Accept':'application/vnd.github+json'};repo=os.environ['GITHUB_REPOSITORY'];branch=os.environ['GITHUB_REF_NAME']
def api(path,body=None,method='POST'):
 r=urllib.request.Request('https://api.github.com/repos/'+repo+path,headers=headers,method='GET' if body is None else method,data=None if body is None else json.dumps(body).encode())
 with urllib.request.urlopen(r,timeout=120) as f:return json.load(f)
ref=api('/git/ref/heads/'+branch)['object']['sha'];treebase=api('/git/commits/'+ref)['tree']['sha'];entries=[]
for name in list(files)+['index.json','freeze-log.txt']:
 p=out/name;blob=api('/git/blobs',dict(content=base64.b64encode(p.read_bytes()).decode(),encoding='base64'))['sha'];entries.append(dict(path='apple-iphone-macbook/review-prep/'+name,mode='100644',type='blob',sha=blob))
for attempt in range(3):
 ref=api('/git/ref/heads/'+branch)['object']['sha'];treebase=api('/git/commits/'+ref)['tree']['sha']
 tree=api('/git/trees',dict(base_tree=treebase,tree=entries))['sha'];commit=api('/git/commits',dict(message='Save lossless final soundtrack windows and full-time visual review frames [skip ci]',tree=tree,parents=[ref]))['sha']
 print(json.dumps(dict(review_commit=commit,master_sha256=meta['sha256'],files=len(files),coverage=[0,44])),flush=True)
 try:
  api('/git/refs/heads/'+branch,dict(sha=commit,force=False),method='PATCH');break
 except urllib.error.HTTPError as e:
  if e.code!=422 or attempt==2:raise
