import os,json,pathlib,subprocess,hashlib,base64,urllib.request,urllib.error
M='09a52a5ac9cf1d6f3e14fe21a9b308c6ee7cffaf';P='apple-iphone-macbook/2027-01-01/worker/aip-2027-01-01-short-cool-macbook'
src=pathlib.Path(P);out=pathlib.Path('apple-review-prep');out.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def run(a):subprocess.run(list(map(str,a)),check=True,stdout=subprocess.DEVNULL)
meta=json.loads((src/'metadata.json').read_text());tech=json.loads((src/'technical.json').read_text());assert sha(src/'final-audio.m4a')==tech['review_files']['final-audio.m4a']['sha256']
index=json.loads(pathlib.Path('apple-iphone-macbook/review-prep/index.json').read_text());assert index['master_sha256']==meta['sha256']
files=index['files'];names=[];windows=[(0,11.5),(10.5,22.5),(21.5,33.5),(32.5,44)]
for i,(start,end) in enumerate(windows):
 p=out/f'audio-{i}.wav';run(['ffmpeg','-y','-v','error','-i',src/'final-audio.m4a','-ss',start,'-t',end-start,'-c:a','pcm_s16le',p]);files[p.name]['sha256']=sha(p);files[p.name]['size']=p.stat().st_size;names.append(p.name)
index['process']='Canonical PCM16 WAV decoded from the exact final AAC, overlapping intervals cover0-44s. All44 prior exact-master review frames and their hashes unchanged. No new speech or video render.'
(out/'index.json').write_text(json.dumps(index,indent=2));names.append('index.json')
headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Accept':'application/vnd.github+json'};repo=os.environ['GITHUB_REPOSITORY'];branch=os.environ['GITHUB_REF_NAME']
def api(path,body=None,method='POST'):
 r=urllib.request.Request('https://api.github.com/repos/'+repo+path,headers=headers,method='GET' if body is None else method,data=None if body is None else json.dumps(body).encode())
 with urllib.request.urlopen(r,timeout=120) as f:return json.load(f)
ref=api('/git/ref/heads/'+branch)['object']['sha'];treebase=api('/git/commits/'+ref)['tree']['sha'];entries=[]
for name in names:
 p=out/name;blob=api('/git/blobs',dict(content=base64.b64encode(p.read_bytes()).decode(),encoding='base64'))['sha'];entries.append(dict(path='apple-iphone-macbook/review-prep/'+name,mode='100644',type='blob',sha=blob))
for attempt in range(3):
 ref=api('/git/ref/heads/'+branch)['object']['sha'];treebase=api('/git/commits/'+ref)['tree']['sha']
 tree=api('/git/trees',dict(base_tree=treebase,tree=entries))['sha'];commit=api('/git/commits',dict(message='Save lossless final soundtrack windows and full-time visual review frames [skip ci]',tree=tree,parents=[ref]))['sha']
 print(json.dumps(dict(review_commit=commit,master_sha256=meta['sha256'],files=len(files),coverage=[0,44])),flush=True)
 try:
  api('/git/refs/heads/'+branch,dict(sha=commit,force=False),method='PATCH');break
 except urllib.error.HTTPError as e:
  if e.code!=422 or attempt==2:raise
