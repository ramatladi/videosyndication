import json, os, re, hashlib, time, sys
from pathlib import Path
from urllib.parse import urlparse
import requests

def log(*args):
    print('CM:',*args,flush=True)

def require(condition,why):
    if not condition:
        log(why)
        sys.exit(1)

def checked(r):
    if not r.ok:
        reason='unknown'
        try:
            e=r.json()['error']
            reason=e if isinstance(e,str) else e['errors'][0]['reason']
        except Exception:
            pass
        require(False,'HTTP %d %s'%(r.status_code,reason if re.fullmatch('[a-zA-Z_]{1,64}',reason) else 'error'))
    return r

cid='UCxb1uOQ2AHPrEx5QPzJHoyA'
env=os.environ
def stage(item):
    dest=Path('/tmp')/('cm-'+item['format']+'.mp4')
    digest=hashlib.sha256()
    with dest.open('wb') as f:
        for sha in item['blobs']:
            require(re.fullmatch('[0-9a-f]{40}',sha),'invalid blob')
            url='https://api.github.com/repos/ramatladi/videosyndication/git/blobs/'+sha
            data=checked(requests.get(url,headers={'Authorization':'Bearer '+env['GH_READ'],'Accept':'application/vnd.github.raw+json'},timeout=60)).content
            digest.update(data)
            f.write(data)
    require(digest.hexdigest()==item['sha256'],'checksum mismatch')
    log('verified media',item['format'])
    return dest

if not env.get('CHANNEL') or not env.get('REFRESH'):
    log('missing',*[k for k in ['CHANNEL','REFRESH'] if not env.get(k)])
    request=json.loads(Path('career-marvel/request.json').read_text())
    for entry in request.get('items',[]):
        stage(entry)
    require(False,'waiting for Career Marvel registration')
for key in ['CLIENT','CLIENT_SECRET','CHANNEL','REFRESH']:
    require(env.get(key),'missing '+key)
require(env['CHANNEL']==cid,'channel secret mismatch')
token=checked(requests.post('https://oauth2.googleapis.com/token',data=dict(client_id=env['CLIENT'],client_secret=env['CLIENT_SECRET'],refresh_token=env['REFRESH'],grant_type='refresh_token'),timeout=30)).json()['access_token']
auth={'Authorization':'Bearer '+token}
def get(endpoint,**params):
    return checked(requests.get('https://www.googleapis.com/youtube/v3/'+endpoint,headers=auth,params=params,timeout=40)).json()
ch=get('channels',mine='true',part='id,snippet,contentDetails')['items']
require(len(ch)==1 and ch[0]['id']==cid and ch[0]['snippet']['customUrl'].lower().lstrip('@')=='careermarvel','identity mismatch')
log('verified Career Marvel ID and handle')
playlist=ch[0]['contentDetails']['relatedPlaylists']['uploads']
def videos(ids):
    if not ids:
        return []
    return get('videos',part='id,snippet,status,contentDetails',id=','.join(ids))['items']
def existing():
    records=[]
    page=''
    while True:
        p=get('playlistItems',playlistId=playlist,part='contentDetails',maxResults=50,pageToken=page)
        ids=[x['contentDetails']['videoId'] for x in p['items']]
        records.extend(videos(ids))
        page=p.get('nextPageToken')
        if not page:
            break
    log('uploads',len(records))
    return records
rows=existing()
for v in rows[:5]:
    log(v['id'],v['status']['privacyStatus'],v['status']['uploadStatus'])

def upload(item,path):
    snippet=dict(title=item['title'],description=item['description'],tags=item['tags']+[item['marker']],categoryId='27',defaultLanguage='en-US',defaultAudioLanguage='en-US')
    status=dict(privacyStatus='public',selfDeclaredMadeForKids=False,containsSyntheticMedia=True)
    init=checked(requests.post('https://www.googleapis.com/upload/youtube/v3/videos',params=dict(uploadType='resumable',part='snippet,status'),json=dict(snippet=snippet,status=status),headers={**auth,'X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':str(path.stat().st_size)},timeout=45))
    url=init.headers['Location']
    require(urlparse(url).scheme=='https' and urlparse(url).hostname.endswith('.googleapis.com'),'invalid upload destination')
    with path.open('rb') as f:
        v=checked(requests.put(url,headers={**auth,'Content-Type':'video/mp4'},data=f,timeout=300,allow_redirects=False)).json()
    log('insert',item['format'],v['id'],v['status']['privacyStatus'])
    return v['id']

def release():
    req=json.loads(Path('career-marvel/request.json').read_text())
    if req['mode']=='check':
        return
    require(req['mode']=='publish' and req['channel']==cid,'wrong request')
    require([i['format'] for i in req['items']]==['full','short'],'invalid pair')
    todo=[]
    ids=[]
    for i in req['items']:
        matches=[v['id'] for v in rows if i['marker'] in v['snippet'].get('tags',[]) or v['snippet']['title']==i['title']]
        if matches:
            log('already on channel',matches[0])
            ids.append(matches[0])
        else:
            todo.append((i,stage(i)))
    for i,path in todo:
        ids.append(upload(i,path))
    for attempt in range(40):
        results=videos(ids)
        done=0
        for v in results:
            s=v['status']
            require(v['snippet']['channelId']==cid,'unexpected channel')
            log('result',v['id'],s['privacyStatus'],s['uploadStatus'],v['contentDetails']['duration'])
            require(s['uploadStatus'] in ('uploaded','processed'),'processing failed')
            if s['uploadStatus']=='processed' and s['privacyStatus']=='public':
                done+=1
        if done==2:
            log('both public and processed')
            return
        time.sleep(12)
    require(False,'verification pending')
try:
    release()
except Exception as exc:
    log('release error',type(exc).__name__)
    sys.exit(1)
