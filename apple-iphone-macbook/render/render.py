import os,re,json,pathlib,urllib.request,urllib.error,subprocess,hashlib,base64,textwrap,math,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ROOT=pathlib.Path('apple-work');ROOT.mkdir(exist_ok=True)
SLUG='aip-2027-01-01-short-cool-macbook'; CHANNEL='UCsBPaRwzqx6znY7SmYh9ytw'
PREFIX='apple-iphone-macbook/2027-01-01/worker/'+SLUG
stage='https://apple-channel-stage.ramatladi-mphela.workers.dev'
def run(args):subprocess.run([str(a) for a in args],check=True,stdout=subprocess.DEVNULL)
def fetch(url,path):
 req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (compatible; channel-production/1.0)'})
 with urllib.request.urlopen(req,timeout=120) as r,open(path,'wb') as f:
  while b:=r.read(1024*1024):f.write(b)
def probe(p):return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(p)]))
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def font(n,bold=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',n)
def wrap(s,n=25):return textwrap.wrap(s,width=n,break_long_words=False,break_on_hyphens=False)
for name in ['music.wav','narration.wav']:fetch(stage+'/audio/'+name,ROOT/name)
# The channel's own live brand image; no use of an unrelated stock image as its identity.
channel_html=urllib.request.urlopen(urllib.request.Request('https://www.youtube.com/channel/'+CHANNEL,headers={'User-Agent':'Mozilla/5.0'}),timeout=60).read().decode()
mat=re.search(r'<meta property="og:image" content="([^"]+)"',channel_html)
if not mat:mat=re.search(r'<meta content="([^"]+)" property="og:image"',channel_html)
if not mat:raise RuntimeError('Exact live channel brand image unavailable')
fetch(mat.group(1).replace('&amp;','&'),ROOT/'brand.jpg')
clips=[
 (16446616,'TREEDEO.ST','https://www.pexels.com/video/working-with-a-laptop-apple-16446616/'),
 (12692032,'Anna Shvets','https://www.pexels.com/video/a-person-sitting-at-a-table-using-a-laptop-computer-12692032/'),
 (852057,'Life Of Pix','https://www.pexels.com/video/typing-on-keyboard-of-macbook-pro-852057/'),
 (853765,'Coverr','https://www.pexels.com/video/typing-on-a-macbook-853765/'),
 (4065634,'cottonbro studio','https://www.pexels.com/video/hands-desk-laptop-office-4065634/')]
rights=[]
for ident,creator,source in clips:
 path=ROOT/(str(ident)+'.mp4')
 fetch('https://www.pexels.com/download/video/'+str(ident)+'/',path)
 p=probe(path);streams=p['streams']
 # Selected stock is footage only; reject any clip with an audio stream.
 if any(s['codec_type']=='audio' for s in streams):raise RuntimeError('Stock clip has audio: '+str(ident))
 v=next(s for s in streams if s['codec_type']=='video')
 if float(p['format']['duration'])<7:raise RuntimeError('Stock too short')
 rights.append(dict(id=ident,creator=creator,source=source,licence='https://www.pexels.com/license/',reuse='Pexels permits commercial use and modification; no endorsement implied',sha256=sha(path),width=v['width'],height=v['height'],audio_streams=0))
# Eight substantially edited shots: five unique real footage sources plus original animated advice.
scenes=[(16446616,0,4.5,'WARM MACBOOK?','Start with where you use it'),
 (12692032,1,5.0,'WARM CAN BE NORMAL','Your setup still matters'),
 (852057,1,4.9,'CHOOSE A STABLE DESK','Keep good ventilation'),
 (853765,1,4.1,'KEEP THE KEYBOARD CLEAR','No covers while in use'),
 (4065634,1,4.2,'GIVE AIRFLOW ROOM','Keep openings clear, if present'),
 (12692032,7,5.7,'10–35°C','50–95°F ambient temperature'),
 (852057,12,4.8,'SKIP THE PARKED CAR','Temperatures can exceed the range'),
 (4065634,6,5.8,'CHECK ACTIVITY MONITOR','Look for busy processes'),
 (16446616,3,5.0,'ROOM TO BREATHE','Persistent issue? Contact Apple')]
# Source out-points and all durations are checked before rendering.
W,H=1080,1920
brand=Image.open(ROOT/'brand.jpg').convert('RGB').resize((100,100))
mask=Image.new('L',(100,100),0);ImageDraw.Draw(mask).ellipse((0,0,99,99),fill=255)
for i,(ident,start,duration,head,sub) in enumerate(scenes):
 info=probe(ROOT/(str(ident)+'.mp4'))
 if start+duration>float(info['format']['duration'])+.05:raise RuntimeError('Shot out point exceeds source '+str(ident))
 panel=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(panel)
 d.rounded_rectangle((40,50,950,180),radius=30,fill=(4,12,34,210))
 panel.paste(brand,(60,65),mask)
 d.text((185,76),'APPLE IPHONE MACBOOK',font=font(32,True),fill='white')
 d.text((185,124),'@iPhoneMacBookExplained',font=font(26),fill=(105,189,255))
 d.rounded_rectangle((50,270,950,505),radius=28,fill=(4,12,34,225))
 yy=295
 for line in wrap(head,24):d.text((84,yy),line,font=font(58,True),fill='white');yy+=72
 d.text((84,yy+4),sub,font=font(29),fill=(111,196,255))
 d.text((64,1750),'ILLUSTRATIVE FOOTAGE • SOURCES IN DESCRIPTION',font=font(22),fill=(220,230,245))
 # Gentle bottom gradient keeps actual moving footage visible behind captions.
 for y in range(1310,1720):d.line((0,y,W,y),fill=(3,9,25,int((y-1310)/410*180)))
 panel.save(ROOT/f'overlay{i}.png')
 vf=f'[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=30,setsar=1[v];[v][1:v]overlay=0:0'
 if i==5:
  vf+=",drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='▼':fontcolor=0x72c6ff:fontsize=56:x='190+min(t/4.5,1)*550':y=560"
 run(['ffmpeg','-y','-v','error','-ss',start,'-i',ROOT/(str(ident)+'.mp4'),'-i',ROOT/f'overlay{i}.png','-filter_complex',vf,'-t',duration,'-an','-c:v','libx264','-preset','fast','-crf','22','-pix_fmt','yuv420p','-threads','2',ROOT/f'scene{i}.mp4'])
(ROOT/'concat.txt').write_text('\n'.join("file '"+str((ROOT/f'scene{i}.mp4').resolve())+"'" for i in range(len(scenes))))
run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',ROOT/'concat.txt','-c','copy',ROOT/'picture.mp4'])
# Normalize narration separately, then use a restrained original underscore.
run(['ffmpeg','-y','-v','error','-i',ROOT/'narration.wav','-af','loudnorm=I=-16:TP=-1.5:LRA=9','-ar','48000',ROOT/'speech.wav'])
run(['ffmpeg','-y','-v','error','-i',ROOT/'speech.wav','-i',ROOT/'music.wav','-filter_complex','[1:a]volume=0.08,afade=t=in:st=0:d=0.4,afade=t=out:st=39:d=5[m];[0:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=9[a]','-map','[a]','-t','44','-ar','48000',ROOT/'mix.wav'])
# Time captions to the actual rendered words, then independently review the encoded audio/video.
from faster_whisper import WhisperModel
model=WhisperModel('tiny.en',device='cpu',compute_type='int8')
segs,inf=model.transcribe(str(ROOT/'speech.wav'),language='en',word_timestamps=True,vad_filter=False,beam_size=5)
words=[w for s in list(segs) for w in (s.words or [])]
transcript=' '.join(w.word.strip() for w in words)
if len(words)<65:raise RuntimeError('Missing speech or unreliable ASR')
(ROOT/'asr.json').write_text(json.dumps([dict(start=w.start,end=w.end,text=w.word) for w in words]))
def astime(t):
 return f'{int(t//3600)}:{int(t//60)%60:02}:{int(t)%60:02}.{int(t%1*100):02}'
ass='''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Main,DejaVu Sans,64,&H00FFFFFF,&H00FFFFFF,&H00080A14,&H80000000,-1,0,0,0,100,100,0,0,1,4,0,2,80,180,420,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
'''
for i in range(0,len(words),5):
 group=words[i:i+5];line=' '.join(x.word.strip() for x in group).replace('macbook','MacBook').replace('{','').replace('}','')
 ass+=f'Dialogue: 0,{astime(group[0].start)},{astime(group[-1].end+.08)},Main,,0,0,0,,{line}\n'
(ROOT/'captions.ass').write_text(ass)
run(['ffmpeg','-y','-v','error','-i',ROOT/'picture.mp4','-i',ROOT/'mix.wav','-vf',"ass="+str(ROOT/'captions.ass'),'-map','0:v','-map','1:a','-t','44','-c:v','libx264','-preset','fast','-crf','22','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-threads','2',ROOT/'short.mp4'])
run(['ffmpeg','-y','-v','error','-i',ROOT/'short.mp4','-f','null','-'])
run(['ffmpeg','-y','-v','error','-i',ROOT/'short.mp4','-vn','-c:a','copy',ROOT/'final-audio.m4a'])
for i,(start,dur) in enumerate([(0,22),(22,22)]):
 run(['ffmpeg','-y','-v','error','-ss',start,'-i',ROOT/'short.mp4','-t',dur,'-c','copy','-avoid_negative_ts','make_zero',ROOT/f'review-{i}.mp4'])
# Cover and contact evidence are selected from the actual master.
run(['ffmpeg','-y','-v','error','-ss','1','-i',ROOT/'short.mp4','-frames:v','1',ROOT/'cover.jpg'])
run(['ffmpeg','-y','-v','error','-i',ROOT/'cover.jpg','-vf','scale=720:1280','-frames:v','1',ROOT/'thumbnail.jpg'])
frames=[]
for i,t in enumerate([1,6,11,16,20,26,31,36,42]):
 p=ROOT/f'frame{i}.jpg';run(['ffmpeg','-y','-v','error','-ss',t,'-i',ROOT/'short.mp4','-frames:v','1','-vf','scale=270:480',p]);frames.append(Image.open(p).copy())
contact=Image.new('RGB',(810,1440))
for i,img in enumerate(frames):contact.paste(img,((i%3)*270,(i//3)*480))
contact.save(ROOT/'contact.jpg',quality=90)
credits='\n'.join(f"{x['creator']} — {x['source']}" for x in rights)
description="""MacBook running warm? Start with the surface and airflow. This Short explains Apple's guidance on stable work surfaces, keeping the keyboard and any vents clear, ambient operating temperature, parked cars and Activity Monitor.
Source: Apple Support, Keep your Mac laptop within acceptable operating temperatures: https://support.apple.com/102336 (checked 1 January 2027).
Illustrative stock footage; models shown vary. This is not a thermal test.
Footage credits (Pexels licence: https://www.pexels.com/license/):
"""+credits+"""
Original explanatory script and editing. AI-generated narration and original instrumental score created with Sound.
Independent channel, not affiliated with or endorsed by Apple.
#MacBook #MacBookTips #Apple #Shorts
Release: aip-2027-01-01-short-cool-macbook"""
master=ROOT/'short.mp4';data=master.read_bytes();partsize=8*1024*1024;parts=[]
for i,offset in enumerate(range(0,len(data),partsize)):
 b=data[offset:offset+partsize];name=f'part-{i:03}.bin';(ROOT/name).write_bytes(b);parts.append(dict(name=name,size=len(b),sha256=hashlib.sha256(b).hexdigest()))
index=dict(slug=SLUG,channel_id=CHANNEL,size=len(data),sha256=sha(master),parts=parts)
(ROOT/'index.json').write_text(json.dumps(index,separators=(',',':')))
metadata=dict(slug=SLUG,channel_id=CHANNEL,handle='@iPhoneMacBookExplained',format='short',title='MacBook Running Warm? Start With This #Shorts',description=description,tags=['MacBook','MacBook tips','Apple','MacBook overheating','computer care'],made_for_kids=False,altered_or_synthetic_content=False,sha256=sha(master),size=len(data),index_sha256=sha(ROOT/'index.json'),thumbnail_sha256=sha(ROOT/'thumbnail.jpg'))
reviewfiles={p.name:dict(sha256=sha(p),size=p.stat().st_size) for p in [ROOT/'short.mp4',ROOT/'final-audio.m4a',ROOT/'review-0.mp4',ROOT/'review-1.mp4']}
(ROOT/'metadata.json').write_text(json.dumps(metadata,indent=2));(ROOT/'rights.json').write_text(json.dumps(rights,indent=2))
(ROOT/'technical.json').write_text(json.dumps(dict(master=probe(master),sha256=sha(master),full_decode='pass',asr=transcript,review_files=reviewfiles),indent=2))
# Persist all output in an immutable cloud Git commit. No YouTube publication here.
token=os.environ['GH_TOKEN'];repo=os.environ['GITHUB_REPOSITORY'];branch=os.environ['GITHUB_REF_NAME']
headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json'}
def api(path,body=None,method='POST'):
 req=urllib.request.Request('https://api.github.com/repos/'+repo+path,headers=headers,method='GET' if body is None else method,data=None if body is None else json.dumps(body).encode())
 with urllib.request.urlopen(req,timeout=120) as f:return json.load(f)
ref=api('/git/ref/heads/'+branch)['object']['sha'];treebase=api('/git/commits/'+ref)['tree']['sha']
names=['metadata.json','index.json','thumbnail.jpg','cover.jpg','contact.jpg','rights.json','technical.json','asr.json','captions.ass','final-audio.m4a','review-0.mp4','review-1.mp4']+[p['name'] for p in parts]
entries=[]
for name in names:
 p=ROOT/name;blob=api('/git/blobs',dict(content=base64.b64encode(p.read_bytes()).decode(),encoding='base64'));entries.append(dict(path=PREFIX+'/'+name,mode='100644',type='blob',sha=blob['sha']))
tree=api('/git/trees',dict(base_tree=treebase,tree=entries))['sha']
commit=api('/git/commits',dict(message='Apple Short cloud render; held pending independent QA and owner channel consent [skip ci]',tree=tree,parents=[ref]))['sha']
api('/git/refs/heads/'+branch,dict(sha=commit,force=False),method='PATCH')
print(json.dumps(dict(media_commit=commit,prefix=PREFIX,master_sha256=sha(master),bytes=len(data),duration=probe(master)['format']['duration'],publication='not attempted')))
