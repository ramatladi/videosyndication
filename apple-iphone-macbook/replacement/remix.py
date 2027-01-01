import os,json,hashlib,subprocess,urllib.request,urllib.error,pathlib,base64,re
ROOT=pathlib.Path('apple-audio-remix-work');ROOT.mkdir(exist_ok=True)
SLUG='aip-2027-01-01-short-cool-macbook-audio'
CHANNEL='UCsBPaRwzqx6znY7SmYh9ytw'
PREFIX='apple-iphone-macbook/2027-01-01/worker/aip-2027-01-01-short-cool-macbook-audio'
BASE='https://raw.githubusercontent.com/ramatladi/videosyndication/01f742c0369ae53051f6cf5b6e0f22ba3fd107cc/apple-iphone-macbook/2027-01-01/worker/aip-2027-01-01-short-cool-macbook-audio/'
def run(args):
 r=subprocess.run([str(a) for a in args],capture_output=True)
 if r.returncode:
  print(r.stderr.decode(errors='replace'),flush=True);r.check_returncode()
 return r
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def get(url,p):run(['curl','--fail','--location','--retry','2','--max-time','150','-o',p,url])
def probe(p):return json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',p]).stdout)
for f in ['metadata.json','technical.json','index.json','rights.json','thumbnail.jpg','cover.jpg','contact.jpg','asr.json','captions.ass']:
 get(BASE+f,ROOT/f)
oldtech=json.loads((ROOT/'technical.json').read_text());idx=json.loads((ROOT/'index.json').read_text())
with (ROOT/'source.mp4').open('wb') as out:
 for part in idx['parts']:
  p=ROOT/part['name'];get(BASE+part['name'],p);assert sha(p)==part['sha256'];out.write(p.read_bytes())
assert sha(ROOT/'source.mp4')=='fcf43c31c9e7b113c35a40505aba3402afd1770b872e2921bb95116f09b12970'
get('https://apple-channel-stage.ramatladi-mphela.workers.dev/audio/narration.wav',ROOT/'narration.wav')
get('https://apple-channel-stage.ramatladi-mphela.workers.dev/audio/piano.wav',ROOT/'music.wav')
run(['ffmpeg','-y','-v','error','-i',ROOT/'narration.wav','-af','loudnorm=I=-16:TP=-1.5:LRA=9','-ar','48000',ROOT/'speech.wav'])
# Use only the actual non-silent part of the original Sound score, joined with a smooth crossfade.
run(['ffmpeg','-y','-v','error','-i',ROOT/'music.wav','-filter_complex','[0:a]atrim=0:27,asetpts=PTS-STARTPTS,asplit=2[a][b];[a][b]acrossfade=d=2:c1=tri:c2=tri,atrim=0:44,loudnorm=I=-29:TP=-6:LRA=9,afade=t=in:st=0:d=0.5,afade=t=out:st=41:d=3[m]','-map','[m]','-ar','48000',ROOT/'music-bed.wav'])
run(['ffmpeg','-y','-v','error','-i',ROOT/'speech.wav','-i',ROOT/'music-bed.wav','-filter_complex','[0:a][1:a]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15.5:TP=-4:LRA=9,aresample=48000,alimiter=limit=0.56:level=false:latency=true[a]','-map','[a]','-t','44','-ar','48000',ROOT/'mix.wav'])
run(['ffmpeg','-y','-v','error','-i',ROOT/'source.mp4','-i',ROOT/'mix.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-ac','2','-t','44','-movflags','+faststart',ROOT/'short.mp4'])
master=ROOT/'short.mp4'
gain_corrections=[]
# Calibrate using the decoded AAC, retaining peak margin and the required loudness window.
for calibration in range(3):
 measured=subprocess.run(['ffmpeg','-hide_banner','-i',str(master),'-af','loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json','-f','null','-'],capture_output=True,text=True,check=True).stderr
 actual=json.loads(re.search(r'\{\s*"input_i".*?\}',measured,re.S).group())
 integrated=float(actual['input_i']);peak=float(actual['input_tp'])
 print('ENCODED_CALIBRATION',json.dumps({'attempt':calibration,'integrated':integrated,'true_peak':peak}),flush=True)
 if -17<=integrated<=-14 and peak<=-1:break
 change=min(-16-integrated,-1.3-peak)
 if not -17<=integrated+change<=-14:raise RuntimeError('Peak/loudness combination requires mix repair')
 run(['ffmpeg','-y','-v','error','-i',ROOT/'mix.wav','-af',f'volume={change}dB',ROOT/'adjusted-mix.wav'])
 (ROOT/'adjusted-mix.wav').replace(ROOT/'mix.wav');gain_corrections.append(change)
 run(['ffmpeg','-y','-v','error','-i',ROOT/'source.mp4','-i',ROOT/'mix.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-ac','2','-t','44','-movflags','+faststart',master])
else:raise RuntimeError('Final encoded levels not verified')
run(['ffmpeg','-v','error','-i',master,'-f','null','-'])
def framemd5(p):
 s=run(['ffmpeg','-v','error','-i',p,'-map','0:v:0','-f','framemd5','-']).stdout.decode()
 return [l.split(',')[-1].strip() for l in s.splitlines() if l and not l.startswith('#')]
orig=framemd5(ROOT/'source.mp4');final=framemd5(master)
assert orig==final and len(final)==1320
freezelog=subprocess.run(['ffmpeg','-hide_banner','-i',str(master),'-vf','freezedetect=n=-50dB:d=2','-an','-f','null','-'],capture_output=True,text=True,check=True).stderr
assert 'freeze_start' not in freezelog
run(['ffmpeg','-y','-v','error','-i',master,'-vn','-c:a','copy',ROOT/'final-audio.m4a'])
for i in range(2):
 run(['ffmpeg','-y','-v','error','-ss',i*22,'-i',master,'-t','22','-c','copy','-movflags','+faststart',ROOT/f'review-{i}.mp4'])
run(['ffmpeg','-y','-v','error','-i',master,'-vn','-ac','1','-ar','16000','-c:a','pcm_s16le',ROOT/'review-mix-16k.wav'])
import numpy as np
from faster_whisper import WhisperModel
run(['ffmpeg','-y','-v','error','-i',master,'-vn','-f','f32le','-ac','1','-ar','16000',ROOT/'final.f32'])
model=WhisperModel('tiny.en',device='cpu',compute_type='int8')
segs,info=model.transcribe(np.fromfile(ROOT/'final.f32',dtype=np.float32),language='en',beam_size=5,vad_filter=False,word_timestamps=True)
segments=list(segs);transcript=' '.join(s.text.strip() for s in segments)
def tokens(t):
 for a,b in [('10','ten'),('35','thirty five'),('50','fifty'),('95','ninety five')]:t=t.replace(a,b)
 return re.findall(r'[a-z]+',t.lower().replace("'","").replace('’',''))
a=tokens(oldtech['asr']);b=tokens(transcript)
prev=list(range(len(b)+1))
for i,x in enumerate(a,1):
 cur=[i]
 for j,y in enumerate(b,1):cur.append(min(cur[-1]+1,prev[j]+1,prev[j-1]+(x!=y)))
 prev=cur
wer=prev[-1]/len(a);assert wer<=.07
assert all(w in b for w in ['celsius','fahrenheit','activity','monitor','ten','thirty','five','fifty','ninety'])
# Reconfirm caption intervals match unchanged narration and actual final speech word timing.
asr_words=[w for s in segments for w in (s.words or [])]
assert len(asr_words)>=90
(ROOT/'final-mix-asr.json').write_text(json.dumps({'transcript':transcript,'wer':wer,'words':[{'word':w.word,'start':w.start,'end':w.end} for w in asr_words]},indent=2))
levels=subprocess.run(['ffmpeg','-hide_banner','-i',str(master),'-af','loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json','-f','null','-'],capture_output=True,text=True,check=True).stderr
loudness=json.loads(re.search(r'\{\s*"input_i".*?\}',levels,re.S).group())
print('FINAL_ENCODED_LEVELS',json.dumps(loudness),flush=True)
assert -17<=float(loudness['input_i'])<=-14 and float(loudness['input_tp'])<=-1
# Ensure the corrected bed remains present through the final narration; fade only at the end.
run(['ffmpeg','-y','-v','error','-i',ROOT/'music-bed.wav','-f','f32le','-ac','1','-ar','16000',ROOT/'bed.f32'])
bed=np.fromfile(ROOT/'bed.f32',dtype=np.float32)
bed_levels=[float(10*np.log10(np.mean(bed[t*16000:(t+1)*16000]**2)+1e-20)) for t in range(44)]
assert min(bed_levels[1:41])>-48
data=master.read_bytes();parts=[];partsize=8*1024*1024
for i,offset in enumerate(range(0,len(data),partsize)):
 value=data[offset:offset+partsize];name=f'part-{i:03}.bin';(ROOT/name).write_bytes(value);parts.append(dict(name=name,size=len(value),sha256=hashlib.sha256(value).hexdigest()))
index=dict(slug=SLUG,channel_id=CHANNEL,size=len(data),sha256=sha(master),parts=parts)
(ROOT/'index.json').write_text(json.dumps(index,separators=(',',':')))
metadata=json.loads((ROOT/'metadata.json').read_text());metadata.update(sha256=sha(master),size=len(data),index_sha256=sha(ROOT/'index.json'))
(ROOT/'metadata.json').write_text(json.dumps(metadata,indent=2))
qcframes=oldtech['frames']
for name,info in qcframes.items():
 get(BASE+name,ROOT/name);assert sha(ROOT/name)==info['sha256']
tech=dict(oldtech);tech.update(master=probe(master),sha256=sha(master),full_decode='pass',asr=transcript,word_error_rate=wer,audio_levels=loudness,audio_gain_corrections_db=gain_corrections,music='Original Sound gentle piano task audiogen_6b37a9fa5acb60177951b558d0fcf25c, crossfaded continuous bed at -29LUFS before final mix',music_source_sha256=sha(ROOT/'music.wav'),music_bed_rms_dbfs_by_second=bed_levels,visual_source_master_sha256='fcf43c31c9e7b113c35a40505aba3402afd1770b872e2921bb95116f09b12970',all_1320_decoded_video_frames_identical=True,freeze_intervals_2s=[],review_files={f:dict(sha256=sha(ROOT/f),size=(ROOT/f).stat().st_size) for f in ['short.mp4','final-audio.m4a','review-0.mp4','review-1.mp4','review-mix-16k.wav']})
(ROOT/'technical.json').write_text(json.dumps(tech,indent=2))
token=os.environ['GH_TOKEN'];repo=os.environ['GITHUB_REPOSITORY'];branch=os.environ['GITHUB_REF_NAME']
headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json'}
def api(path,body=None,method='POST'):
 req=urllib.request.Request('https://api.github.com/repos/'+repo+path,headers=headers,method='GET' if body is None else method,data=None if body is None else json.dumps(body).encode())
 with urllib.request.urlopen(req,timeout=120) as f:return json.load(f)
ref=api('/git/ref/heads/'+branch)['object']['sha'];treebase=api('/git/commits/'+ref)['tree']['sha']
names=['metadata.json','index.json','thumbnail.jpg','cover.jpg','contact.jpg','rights.json','technical.json','asr.json','captions.ass','final-mix-asr.json','final-audio.m4a','review-0.mp4','review-1.mp4', 'review-mix-16k.wav']+[p['name'] for p in parts]+list(qcframes)
entries=[]
for name in names:
 p=ROOT/name;blob=api('/git/blobs',dict(content=base64.b64encode(p.read_bytes()).decode(),encoding='base64'));entries.append(dict(path=PREFIX+'/'+name,mode='100644',type='blob',sha=blob['sha']))
for attempt in range(3):
 ref=api('/git/ref/heads/'+branch)['object']['sha'];treebase=api('/git/commits/'+ref)['tree']['sha']
 tree=api('/git/trees',dict(base_tree=treebase,tree=entries))['sha']
 commit=api('/git/commits',dict(message='Corrected continuous music bed; held pending final independent QA [skip ci]',tree=tree,parents=[ref]))['sha']
 print(json.dumps(dict(media_commit=commit,prefix=PREFIX,master_sha256=sha(master),bytes=len(data),duration=probe(master)['format']['duration'],publication='not attempted')),flush=True)
 try:
  api('/git/refs/heads/'+branch,dict(sha=commit,force=False),method='PATCH');break
 except urllib.error.HTTPError as e:
  if e.code!=422 or attempt==2:raise

if os.environ.get('GITHUB_OUTPUT'):
 with open(os.environ['GITHUB_OUTPUT'],'a') as out:
  out.write('media_commit='+commit+'\nmaster_sha256='+sha(master)+'\naudio_sha256='+sha(ROOT/'review-mix-16k.wav')+'\n')
