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
