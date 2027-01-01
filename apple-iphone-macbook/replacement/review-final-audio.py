import re,os,json,hashlib,subprocess,urllib.request,base64,pathlib,urllib.error
ROOT=pathlib.Path('audio-review-work');ROOT.mkdir(exist_ok=True)
def get(url,path):
 subprocess.run(['curl','--fail','--location','--retry','2','--max-time','300','-o',str(path),url],check=True)
media_commit=os.environ['REVIEW_MEDIA_COMMIT'];master_sha=os.environ['REVIEW_MASTER_SHA'];pcm_sha=os.environ['REVIEW_PCM_SHA']
assert re.fullmatch('[a-f0-9]{40}',media_commit) and re.fullmatch('[a-f0-9]{64}',master_sha) and re.fullmatch('[a-f0-9]{64}',pcm_sha)
get('https://raw.githubusercontent.com/ramatladi/videosyndication/'+media_commit+'/apple-iphone-macbook/2027-01-01/worker/aip-2027-01-01-short-cool-macbook-audio/review-mix-16k.wav',ROOT/'mix.wav')
assert hashlib.sha256((ROOT/'mix.wav').read_bytes()).hexdigest()==pcm_sha
with urllib.request.urlopen('https://huggingface.co/api/models/unsloth/Qwen2.5-Omni-7B-GGUF',timeout=30) as f:info=json.load(f)
rev=info['sha'];names=[x['rfilename'] for x in info['siblings']]
model=next(x for x in names if x.endswith('Q4_K_M.gguf') and not x.startswith('mmproj'))
proj=next(x for x in names if x=='mmproj-F16.gguf')
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(max_workers=2) as ex:
 list(ex.map(lambda n:get('https://huggingface.co/unsloth/Qwen2.5-Omni-7B-GGUF/resolve/'+rev+'/'+n,ROOT/n),[model,proj]))
prompt="""Listen to this audio from beginning to end. First write the complete speech transcription; do not omit it. Then describe the voice, any background music or other sounds, pacing, pronunciation and sound quality. Report anything you actually hear that needs fixing with timestamps. Check whether any words are clipped at the beginning or end and whether music masks speech. Evaluate the audible narration's naturalness and prosody. Give 0-100 quality scores for intelligibility, pronunciation, naturalness, pacing, music_balance, artifacts_free and clean_start_end, where 85 means publishable with only minor imperfections and below 85 needs repair. Say unreviewable if you cannot hear. Do not guess background sounds. Return a clear review in prose with the complete transcript and scores."""
binary=next(pathlib.Path('llama-bin').rglob('llama-mtmd-cli'))
cmd=[str(binary),'-m',str(ROOT/model),'--mmproj',str(ROOT/proj),'--audio',str(ROOT/'mix.wav'),'-p',prompt,'-c','8192','-n','1400','-t','4','--temp','0.2','--seed','20270101','--no-mmproj-offload']
print('Starting independent full-soundtrack audio-understanding review',flush=True)
try:
 result=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=900,env={**os.environ,'LD_LIBRARY_PATH':str(binary.parent.resolve())})
 review={'model':'unsloth/Qwen2.5-Omni-7B-GGUF','model_revision':rev,'llama_cpp_revision':'2836c22f36f803f83b7bf6804f52f3d8ace96562','audio_sha256':pcm_sha,'master_sha256':master_sha,'coverage_seconds':[0,44],'prompt':prompt,'command':cmd,'exit_code':result.returncode,'raw_response':result.stdout,'runtime_log':result.stderr}
except subprocess.TimeoutExpired as e:
 review={'status':'unreviewable_timeout','stdout':str(e.stdout),'stderr':str(e.stderr)}
(ROOT/'review.json').write_text(json.dumps(review,indent=2))
print(json.dumps(review),flush=True)
token=os.environ['GH_TOKEN'];repo=os.environ['GITHUB_REPOSITORY'];branch=os.environ['GITHUB_REF_NAME']
headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json'}
def api(path,body=None,method='POST'):
 req=urllib.request.Request('https://api.github.com/repos/'+repo+path,headers=headers,method='GET' if body is None else method,data=None if body is None else json.dumps(body).encode())
 with urllib.request.urlopen(req,timeout=120) as f:return json.load(f)
blob=api('/git/blobs',dict(content=base64.b64encode((ROOT/'review.json').read_bytes()).decode(),encoding='base64'))['sha']
for attempt in range(3):
 ref=api('/git/ref/heads/'+branch)['object']['sha'];treebase=api('/git/commits/'+ref)['tree']['sha']
 tree=api('/git/trees',dict(base_tree=treebase,tree=[dict(path='apple-iphone-macbook/replacement/review-evidence/corrected-mix-qwen-omni.json',mode='100644',type='blob',sha=blob)]))['sha']
 commit=api('/git/commits',dict(message='Save independent direct-audio review evidence [skip ci]',tree=tree,parents=[ref]))['sha']
 print(json.dumps({'review_commit':commit}),flush=True)
 try:
  api('/git/refs/heads/'+branch,dict(sha=commit,force=False),method='PATCH');break
 except urllib.error.HTTPError as e:
  if e.code!=422 or attempt==2:raise
