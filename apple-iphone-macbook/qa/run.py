import os,json,urllib.request,urllib.error,base64,pathlib,sys,subprocess
root=pathlib.Path('apple-qa');root.mkdir(exist_ok=True)
results={};errors={}
for name in ['audio','video0','video1']:
 try:
  p=subprocess.run(['curl','--fail-with-body','--max-time','600','--silent','--show-error','-X','POST','https://apple-channel-stage.ramatladi-mphela.workers.dev/qa/'+name],capture_output=True,text=True)
  if p.returncode:errors[name]=dict(returncode=p.returncode,body=p.stdout[:4000],error=p.stderr[:4000])
  else:results[name]=json.loads(p.stdout)
 except Exception as e:errors[name]=str(e)
subprocess.run(['curl','--fail-with-body','--max-time','120','--silent','https://apple-channel-stage.ramatladi-mphela.workers.dev/qa/contact','-o',str(root/'contact.jpg')])
(root/'independent-review.json').write_text(json.dumps(dict(results=results,errors=errors),indent=2))
# Store actual cloud reviewer evidence regardless of pass/fail, without altering approval tables.
token=os.environ['GH_TOKEN'];repo=os.environ['GITHUB_REPOSITORY'];branch=os.environ['GITHUB_REF_NAME']
headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json'}
def api(path,body=None,method='POST'):
 req=urllib.request.Request('https://api.github.com/repos/'+repo+path,headers=headers,method='GET' if body is None else method,data=None if body is None else json.dumps(body).encode())
 with urllib.request.urlopen(req,timeout=120) as f:return json.load(f)
ref=api('/git/ref/heads/'+branch)['object']['sha'];treebase=api('/git/commits/'+ref)['tree']['sha']
p=root/'independent-review.json';blob=api('/git/blobs',dict(content=base64.b64encode(p.read_bytes()).decode(),encoding='base64'))['sha']
tree=api('/git/trees',dict(base_tree=treebase,tree=[dict(path='apple-iphone-macbook/cloud-evidence/independent-review.json',mode='100644',type='blob',sha=blob)]))['sha']
commit=api('/git/commits',dict(message='Save independent exact-artifact audio/video review results, not publication approval [skip ci]',tree=tree,parents=[ref]))['sha']
api('/git/refs/heads/'+branch,dict(sha=commit,force=False),method='PATCH')
print(json.dumps(dict(evidence_commit=commit,results=results,errors=errors)))
if errors:sys.exit(1)
for name,r in results.items():
 assessment=r['assessment'];assessment=assessment.get('result',assessment)
 for key,a in assessment['answers'].items():
  if a.get('choice')!='pass' or a.get('probabilities',{}).get('pass',0)<.8:raise RuntimeError('Review held: '+name+'/'+key)

# Cloud endpoint diagnostics enabled; rerun the same exact artifact only.
