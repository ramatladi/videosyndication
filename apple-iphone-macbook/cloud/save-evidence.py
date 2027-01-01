import os,json,pathlib,urllib.request,base64
root=pathlib.Path('apple-iphone-macbook/cloud')
h={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28'}
base='https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']
def api(path,data=None):
 r=urllib.request.Request(base+path,headers=h,data=None if data is None else json.dumps(data).encode(),method='GET' if data is None else 'PUT')
 with urllib.request.urlopen(r) as f:return json.load(f)
for name in ['result.txt','package-lock.json','audit.json','api-types.txt','stage.json','sql-result.json']:
 p=root/name
 if not p.exists():continue
 path='apple-iphone-macbook/cloud-evidence/'+name
 body={'message':'Apple cloud verification evidence [skip ci]','content':base64.b64encode(p.read_bytes()).decode(),'branch':os.environ['GITHUB_REF_NAME']}
 try:body['sha']=api('/contents/'+path+'?ref='+os.environ['GITHUB_REF_NAME'])['sha']
 except urllib.error.HTTPError as e:
  if e.code!=404:raise
 api('/contents/'+path,body)
