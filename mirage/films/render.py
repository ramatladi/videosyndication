"""Build the two film masters from a reviewed shot list with pinned audio and footage.
Usage: python3 render.py queue/YYYY-MM-DD.json export
"""
import concurrent.futures as cf
import hashlib,json,math,os,re,subprocess as sp,sys,time
from pathlib import Path as P
from PIL import Image,ImageDraw,ImageFont
from verify import digest,shots_for,ensure

FF=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y','-xerror','-filter_threads','1','-filter_complex_threads','1','-threads','2']
FPS=30
ROOT=P(__file__).resolve().parent
FONTS='/usr/share/fonts/truetype/dejavu/'
COLORS={
 'ash':'eq=contrast=1.06:saturation=0.44,curves=r=0/0.033 0.50/0.486 1/1:g=0/0.042 0.5/0.515 1/0.99:b=0/0.063 0.5/0.544 1/0.98',
 'silver':'eq=contrast=1.04:saturation=0.64:gamma=1.02,curves=r=0/0.015 0.50/0.506 1/1:g=0/0.026 0.5/0.512 1/0.988:b=0/0.04 0.5/0.522 1/0.94',
 'ember':'eq=contrast=1.041:saturation=0.88:gamma=1.02,curves=r=0/0.028 0.50/0.565 1/1:g=0/0.014 0.5/0.486 1/0.96:b=0/0.024 0.5/0.414 1/0.88',
 'dim':'eq=contrast=0.9:brightness=-0.168:saturation=0.43,curves=r=0/0.04 1/0.65:g=0/0.022 1/0.625:b=0/0.03 1/0.71',
 'night':'eq=contrast=1.035:brightness=-0.015:saturation=0.91:gamma=1.03,curves=r=0/0.01 0.50/0.441 1/0.94:g=0/0.024 0.5/0.486 1/0.99:b=0/0.092 0.5/0.55 1/1',
 'blue':'eq=contrast=1.035:brightness=0.02:gamma=1.05:saturation=1.12,curves=r=0/0.01 0.50/0.507 1/0.99:g=0/0.015 0.5/0.51 1/1:b=0/0.05 0.5/0.507 1/1',
 'title':'eq=brightness=-0.23:contrast=0.76:saturation=1.13,curves=r=0/0 1/0.54:g=0/0.033 1/0.67:b=0/0.111 1/0.91',
 'gold':'eq=contrast=1.04:saturation=1.08,curves=r=0/0.025 0.50/0.535 1/1:g=0/0.025 0.5/0.51 1/0.99:b=0/0.054 0.5/0.475 1/0.95',
 'past':'eq=contrast=1.02:brightness=0.02:saturation=0.66,curves=r=0/0.04 0.5/0.58 1/1:g=0/0.035 0.5/0.527 1/0.99:b=0/0.064 0.5/0.466 1/0.9',
 'pop':'eq=contrast=1.055:saturation=1.19,curves=r=0/0.013 0.50/0.534 1/1:g=0/0.022 0.5/0.51 1/0.99:b=0/0.053 0.5/0.49 1/0.965',
 'mono':'hue=s=0,eq=contrast=1.06:brightness=0.015',
 'neutral':'eq=contrast=1.02:saturation=1.01'
}

def command(args):
    sp.run([str(s) for s in args],check=True)

def retrieve(info,path,is_track=False):
    url=info["url"]
    rule=(r'https://cdn\.creativeclaw\.co/u/[A-Za-z0-9_-]+/audio/[A-Za-z0-9_-]+\.mp3'
          if is_track else r'https://videos\.pexels\.com/video-files/([0-9]+)/\1-(?:[a-z]+_)?[0-9]+_[0-9]+_[0-9]+fps\.mp4')
    ensure(re.fullmatch(rule,url) and re.fullmatch('[0-9a-f]{64}',info["sha256"]),"Unrecognised source")
    if not path.exists():
        tmp=path.with_suffix('.part')
        command(['curl','--fail','--silent','--show-error','--proto','=https','--location','--proto-redir','=https','--max-redirs','4','--retry','3','--connect-timeout','20','--max-time','120','--max-filesize','500000000','--output',tmp,url])
        ensure(digest(tmp)==info['sha256'],"Source changed. Review before continuing.")
        tmp.replace(path)
    ensure(digest(path)==info['sha256'],"Cached source has changed. Stop for review.")

def geometry(file):
    settings=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,duration','-of','json',str(file)]))['streams'][0]
    return int(settings['width']),int(settings['height']),float(settings['duration'])

def type_art(key,plan,w,h):
    art=Image.new('RGBA',(w,h))
    d=ImageDraw.Draw(art)
    design=plan['design']
    accent=design['accent']
    lines=design['lines']
    act=plan['meta']['artist'].upper()
    white='#FFF9DF'
    def text(word,cx,cy,px,ink,face='Sans-Bold',tracking=0,maximum=1700,align='center'):
        def measure(sz):
            font=ImageFont.truetype(FONTS+'DejaVu'+face+'.ttf',sz)
            xs=[font.getlength(ch)+tracking for ch in word]
            return font,xs,sum(xs)-tracking
        px=round(px)
        font,xs,length=measure(px)
        while length>maximum and px>12:
            px-=2
            font,xs,length=measure(px)
        t=font.getbbox(word)
        x=cx-(length/2 if align=='center' else 0)
        y=round(cy-(t[1]+t[3])/2)
        for c,dx in zip(word,xs):
            d.text((round(x),y+3),c,font=font,fill='#0A10294C')
            d.text((round(x),y),c,font=font,fill=ink)
            x+=dx
    if design.get('theme')=='embers':
        white='#FFF6ED'
        if key=='cover':
            for x in range(1110):
                a=int(255*max(0.,min(1.,(1110-x)/663)))
                d.line((x,0,x,h),fill=(22,18,24,a))
            text(act,103,190,38,accent,'Sans-Bold',12,824,'left')
            text(lines[0],93,411,155,white,'Serif',-8,892,'left')
            text(lines[1],83,656,218,accent,'Serif-Italic',-13,890,'left')
            d.line((105,882,254,882),fill=accent,width=4)
            text('MIRAGE TROPICAL RECORDS',104,935,24,white,'Sans',4,780,'left')
        elif key=='title':
            text(act,960,307,32,accent,'Sans-Bold',14,1240)
            text(lines[0],960,479,142,white,'Serif',9,1430)
            text(lines[1],960,688,172,accent,'Serif-Italic',-9,1430)
        elif key=='small':
            for y in range(h):
                a=int(160*max(0,min(1,(y-720)/450)))
                d.line((0,y,w,y),fill=(21,12,19,a))
            text(lines[0],482,1164,103,white,'Serif',5,820)
            text(lines[1],482,1323,161,accent,'Serif-Italic',-9,824)
            text(act,482,1464,32,white,'Sans-Bold',8,774)
        elif key=='label':
            text('MIRAGE',w*.5,511,93,white,'Serif',12)
            text('TROPICAL RECORDS',w*.5,620,27,accent,'Sans',8)
        else:raise ValueError("Unknown type treatment")
        return art
    if key=='clock':
        x,y=(w*.5,h*.682) if w<h else (w*.777,h*.46)
        text('02:10',x,y,112 if w<h else 104,white,'Serif-Italic',-5)
        text('A M',x,y+88,27,accent,'Sans-Bold',5)
    elif key=='title':
        text(act,w*.5,277,37,white,'Sans-Bold',10,1360)
        text(lines[0],w*.5,435,129,white,'Serif-Italic',-8,1450)
        text(lines[1],w*.5,664,250,accent,'Serif-BoldItalic',-15,1620)
    elif key=='small':
        for y in range(880,h):
            a=int(148*min(1.,(y-880)/540))
            d.line((0,y,w,y),fill=(7,13,25,a))
        text(lines[0],w*.46,1129,82,white,'Serif-Italic',-4,820)
        text(lines[1],w*.46,1265,153,accent,'Serif-BoldItalic',-11,820)
        text(act,w*.46,1416,29,white,'Sans-Bold',6,780)
    elif key=='cover':
        for x in range(1170):
            a=int(255*max(0.,min(1.,(1170-x)/657)))
            d.line((x,0,x,h),fill=(7,21,35,a))
        text(act,97,244,34,accent,'Sans-Bold',6,812,'left')
        text(lines[0],81,449,167,white,'Serif-Italic',-9,825,'left')
        text(lines[1],74,686,222,accent,'Serif-BoldItalic',-14,932,'left')
        text('MIRAGE TROPICAL RECORDS',99,938,23,white,'Sans-Bold',5,800,'left')
    elif key=='label':
        text('MIRAGE',w*.5,496,129,white,'Sans-BoldOblique',-8)
        text('T R O P I C A L   R E C O R D S',w*.5,618,26,accent,'Sans-Bold',2)
    else:raise ValueError("Unknown type treatment")
    return art

def headroom(track):
    """Use the same gain on both edits to preserve the dynamics of the recording."""
    r=sp.run(['ffmpeg','-nostdin','-nostats','-hide_banner','-xerror','-i',str(track),
              '-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True,check=True)
    summary=r.stderr.split('Summary:')[-1]
    loudness=float(re.search(r'I:\s*(-?[0-9.]+) LUFS',summary)[1])
    peak=float(re.search(r'Peak:\s*(-?[0-9.]+) dBFS',summary)[1])
    gain=min(0.,-14.0-loudness,-1.6-peak)
    ensure(gain>-6.0,'Master needs a separate level review')
    print(f'Measured original {loudness} LUFS and {peak} dBTP. Applying {gain:.1f} dB to both versions.')
    return f'{gain:.1f}'

def render(plan,out):
    cache=out.parent/'.rushes'
    tmp=out.parent/'.timeline'
    for p in [cache,tmp,out]:p.mkdir(exist_ok=True,parents=True)
    meta=plan['meta']
    ensure(re.fullmatch('mtr[0-9]{3,6}',meta['id']),"Missing track ID")
    track=cache/(meta['id']+'.mp3')
    retrieve(plan['track'],track,True)
    gain=headroom(track)
    def get(k):
        ensure(re.fullmatch('[0-9]+',k),"Unknown asset id")
        f=cache/(k+'.mp4')
        retrieve(plan['assets'][k],f)
        return k,geometry(f)
    with cf.ThreadPoolExecutor(max_workers=5) as pool:
        geo=dict(pool.map(get,plan['assets']))
    def encode(kind,i,shot,count,end):
        w,h=(1920,1080) if kind=='full' else (1080,1920)
        k=str(shot['clip'])
        src=shot['src']; rate=shot['rate']
        iw,ih,limit=geo[k]
        ensure(0.54<=rate<=1.85 and src+count/FPS*rate<=limit+.035,f'Clip too short: {k}, {i}')
        z=shot.get('zoom',1.)
        ensure(1.0<=z<=2.0,"Zoom outside shot limits")
        scale=min(iw/w,ih/h)/z
        cw,ch=int(w*scale/2)*2,int(h*scale/2)*2
        left=max(0,min(iw-cw,int(shot.get('x',.5)*iw-cw/2)))//2*2
        top=max(0,min(ih-ch,int(shot.get('y',.5)*ih-ch/2)))//2*2
        dur=count/FPS
        art=shot.get('text')
        cmd=FF+['-ss',str(src),'-i',cache/(k+'.mp4')]
        filters=f'setpts=(PTS-STARTPTS)/{rate},fps=30:start_time=0:round=near,tpad=stop_mode=clone:stop=2,trim=end_frame={count},setpts=N/(30*TB),crop={cw}:{ch}:{left}:{top},scale={w}:{h}:flags=bicubic,setsar=1,'+COLORS[shot['grade']]+',format=yuv420p'
        fades=f',fade=t=out:st={dur-(1.05 if kind=="full" else .28)}:d={1.05 if kind=="full" else .28}' if end else ''
        typ=tmp/f'{kind}_{i}.png'
        if art:
            type_art(art,plan,w,h).save(typ)
            cmd+=['-loop','1','-framerate','30','-i',typ]
            ease=.36 if kind=='full' else .19
            f=f'[0:v]{filters}[base];[1:v]format=rgba,fade=t=in:st=0:d={ease}:alpha=1,fade=t=out:st={dur-ease-.05}:d={ease}:alpha=1[g];[base][g]overlay=0:0:shortest=1{fades}[final]'
            cmd+=['-filter_complex',f,'-map','[final]']
        else:cmd+=['-vf',filters+fades]
        cmd+=['-frames:v',str(count),'-an','-map_metadata','-1','-c:v','libx264','-threads','2','-preset','veryfast','-crf','17.1','-maxrate','8100k','-bufsize','11000k','-g','60','-bf','2','-x264-params','scenecut=0:aq-mode=3:aq-strength=0.75','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','90000']
        key=hashlib.sha256((str(cmd)+str(plan['design'])+str(meta['artist'])+digest(P(__file__))+plan['assets'][k]['sha256']).encode()).hexdigest()[:18]
        file=tmp/f'{kind}_{key}.mp4'
        if not file.exists():
            temp=file.with_suffix('.tmp.mp4')
            command(cmd+[temp])
            frames=int(sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',temp]))
            ensure(frames==count,f"Frame count mismatch in {kind} shot {i}")
            temp.replace(file)
        return file.name
    cover=plan['cover']
    type_art('cover',plan,1920,1080).save(tmp/'cover.png')
    # Place the two-shot off centre to reserve space for the title.
    command(FF+['-ss',str(cover['src']),'-i',cache/(cover['clip']+'.mp4'),'-i',tmp/'cover.png','-filter_complex','[0:v]scale=2056:1156,crop=1520:1080:270:24,eq=brightness=0.03:contrast=1.08:saturation=1.12,pad=1920:1080:400:0:color=0x071523[photo];[photo][1:v]overlay=0:0,format=yuvj420p','-frames:v','1','-an','-q:v','2','-threads','1',out/'thumb.jpg'])
    for kind in ['short','full']:
        cut=plan[kind]
        seq=shots_for(plan,kind)
        ends=[round(s['at']*FPS) for s in seq]+[round(cut['duration']*FPS)]
        tasks=[(kind,i,s,ends[i+1]-ends[i],i==len(seq)-1) for i,s in enumerate(seq)]
        with cf.ThreadPoolExecutor(max_workers=min(4,max(2,(os.cpu_count() or 4)//2))) as pool:
            data=[]
            for i,name in enumerate(pool.map(lambda t:encode(*t),tasks)):
                if (i+1)%10==0: print(kind,i+1,'shots',flush=True)
                data.append(f"file '{name}'\nduration {(round(ends[i+1]*1000000/FPS)-round(ends[i]*1000000/FPS))/1000000:.6f}\n")
        listing=tmp/(kind+'.txt')
        listing.write_text(''.join(data))
        n=cut['duration']
        af=f'atrim=start={cut["start"]}:duration={n},asetpts=PTS-STARTPTS,aresample=48000,volume={gain}dB'
        if kind=='short':af+=f',afade=t=in:st=0:d=0.034,afade=t=out:st={n-.19}:d=0.19'
        command(FF+['-f','concat','-safe','1','-i',listing,'-i',track,'-map','0:v:0','-map','1:a:0','-map_metadata','-1','-c:v','copy','-af',af,'-c:a','aac','-ac','2','-ar','48000','-b:a','256k','-movflags','+faststart',out/(kind+'.mp4')])
        print('Mastered',kind,flush=True)
    (out/'meta.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':
    render(json.loads(P(sys.argv[1]).read_text()),P(sys.argv[2]).resolve())
