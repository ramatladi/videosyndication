import os,json,hashlib,subprocess,urllib.request,base64,pathlib,urllib.error
ROOT=pathlib.Path('audio-review-work');ROOT.mkdir(exist_ok=True)
def get(url,path):
 subprocess.run(['curl','--fail','--location','--retry','2','--max-time','300','-o',str(path),url],check=True)
get('https://raw.githubusercontent.com/ramatladi/videosyndication/01f742c0369ae53051f6cf5b6e0f22ba3fd107cc/apple-iphone-macbook/2027-01-01/worker/aip-2027-01-01-short-cool-macbook-audio/review-mix-16k.wav',ROOT/'mix.wav')
assert hashlib.sha256((ROOT/'mix.wav').read_bytes()).hexdigest()=='84d87c98909b0242fe58fac56721a6377fa3204854a3d9682f2d7a38ffb4f86c'
with urllib.request.urlopen('https://huggingface.co/api/models/ggml-org/Voxtral-Mini-3B-2507-GGUF',timeout=30) as f:info=json.load(f)
rev=info['sha'];names=[x['rfilename'] for x in info['siblings']]
model=next(x for x in names if x.endswith('Q4_K_M.gguf') and not x.startswith('mmproj'))
proj=next(x for x in names if x.startswith('mmproj') and x.endswith('Q8_0.gguf'))
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(max_workers=2) as ex:
 list(ex.map(lambda n:get('https://huggingface.co/ggml-org/Voxtral-Mini-3B-2507-GGUF/resolve/'+rev+'/'+n,ROOT/n),[model,proj]))
prompt="""Listen directly to the entire supplied 44-second final soundtrack of a YouTube Short, including the beginning and end. Review actual sound, not expectations or any reference transcript. Transcribe all spoken words you hear. Describe voice characteristics, pacing, pauses, background sounds/music and its level relative to speech. Report any mispronounced or clipped words, artifacts, stuttering or unnatural robotic intonation, with timestamps. Check temperature numbers and Celsius/Fahrenheit and Activity Monitor if actually spoken. Evaluate the final spoken words and fade. If you cannot hear/assess audio, say unreviewable. Give a candid release judgment and scores 0-100 separately for intelligibility, pronunciation, naturalness, pacing, music_balance, artifacts_free, clean_start_end. Scores below 85 mean repair needed. 85-89 publishable with minor imperfections, 90-95 clean professional, 96-100 exceptional. Do not give high scores just because content is useful. State any uncertainty. Return a JSON object with transcript, voice_description, background_description, findings, timecoded_coverage, scores, verdict and uncertainty. Do not ask anyone to listen."""
cmd=['llama/build/bin/llama-mtmd-cli','-m',str(ROOT/model),'--mmproj',str(ROOT/proj),'--audio',str(ROOT/'mix.wav'),'-p',prompt,'-c','8192','-n','1800','-t','4','--temp','0.2','--seed','20270101','--no-mmproj-offload']
print('Starting independent full-soundtrack audio-understanding review',flush=True)
try:
 result=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=900)
 review={'model':'ggml-org/Voxtral-Mini-3B-2507-GGUF','model_revision':rev,'llama_cpp_revision':'7f5d6806daf908a21f9ce87afc5ef23eb6e5086e','audio_sha256':'84d87c98909b0242fe58fac56721a6377fa3204854a3d9682f2d7a38ffb4f86c','master_sha256':'fcf43c31c9e7b113c35a40505aba3402afd1770b872e2921bb95116f09b12970','coverage_seconds':[0,44],'prompt':prompt,'command':cmd,'exit_code':result.returncode,'raw_response':result.stdout,'runtime_log':result.stderr}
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
 tree=api('/git/trees',dict(base_tree=treebase,tree=[dict(path='apple-iphone-macbook/replacement/review-evidence/voxtral.json',mode='100644',type='blob',sha=blob)]))['sha']
 commit=api('/git/commits',dict(message='Save independent direct-audio review evidence [skip ci]',tree=tree,parents=[ref]))['sha']
 print(json.dumps({'review_commit':commit}),flush=True)
 try:
  api('/git/refs/heads/'+branch,dict(sha=commit,force=False),method='PATCH');break
 except urllib.error.HTTPError as e:
  if e.code!=422 or attempt==2:raise
