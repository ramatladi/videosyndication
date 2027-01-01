import sqlite3,json,pathlib
schema=pathlib.Path(__file__).with_name('apple-schema.sql').read_text()
def setup():
 c=sqlite3.connect(':memory:');c.executescript(schema);return c
sha='a'*64
def fixture(slug='aip-2027-01-01-short-cool-macbook',fmt='short'):
 m={'slug':slug,'channel_id':'UCsBPaRwzqx6znY7SmYh9ytw','handle':'@iPhoneMacBookExplained','format':fmt,'title':slug,'sha256':sha}
 q={'sha256':sha,'visual_status':'pass','direct_audio_status':'pass','facts_status':'pass','rights_status':'pass','technical_status':'pass','full_coverage':True}
 return m,q
def approve(c,m,q):c.execute('INSERT INTO apple_approvals VALUES(?,?,?,?,?)',(m['slug'],json.dumps(m),'b'*64,json.dumps(q),1))
def queue(c,m,due=1798794000000,status='queued'):c.execute('INSERT INTO apple_release VALUES(?,?,?,?,?,?,?,?)',(m['slug'],m['title'],json.dumps(m),due,status,None,None,1))
passed=0
def denied(fn):
 global passed
 try:fn()
 except sqlite3.IntegrityError:passed+=1;return
 raise AssertionError('invalid operation was accepted')
c=setup();m,q=fixture();denied(lambda:queue(c,m))
for key in ['visual_status','direct_audio_status','facts_status','rights_status','technical_status','full_coverage','sha256']:
 c=setup();m,q=fixture();q.pop(key);denied(lambda:approve(c,m,q))
c=setup();m,q=fixture();approve(c,m,q);queue(c,m);passed+=1
denied(lambda:c.execute('UPDATE apple_approvals SET approved=2'))
denied(lambda:c.execute('DELETE FROM apple_approvals'))
denied(lambda:c.execute("UPDATE apple_release SET title='other'"))
m2,q2=fixture('aip-2027-01-02-short-second');approve(c,m2,q2);queue(c,m2,1798880400000);passed+=1
m4,q4=fixture('aip-2027-01-02-short-third');approve(c,m4,q4);denied(lambda:queue(c,m4,1798880400000))
m3,q3=fixture('aip-2027-01-02-video-distinct','video');approve(c,m3,q3);queue(c,m3,1798880400000);passed+=1
c=setup();m,q=fixture();m['channel_id']='other';denied(lambda:approve(c,m,q))
# Only the owner-approved exact silent launch may mark listening N/A.
def silent_fixture():
 m,q=fixture();m['sha256']='82a01059b4cc495e6851a3213479ee91a834a4f3634e2fab951ceec51e2ed2c1'
 q.update(sha256=m['sha256'],direct_audio_status='na',audio_mode='silent',audio_streams=0,owner_silent_format_approved=True,all_video_frames_identical_to_reviewed_master=True,visual_source_master_sha256='93ae43f6eed0b4d6141166b061e77296f9b5e1ceaaf723b384207a862a90d501',silent_technical_evidence_sha256='c'*64)
 return m,q
c=setup();m,q=silent_fixture();approve(c,m,q);queue(c,m);passed+=1
for key in ['audio_mode','audio_streams','owner_silent_format_approved','all_video_frames_identical_to_reviewed_master','visual_source_master_sha256','silent_technical_evidence_sha256']:
 c=setup();m,q=silent_fixture();q.pop(key);denied(lambda:approve(c,m,q))
for key,value in [('audio_streams',1),('owner_silent_format_approved',False),('silent_technical_evidence_sha256','x'*64)]:
 c=setup();m,q=silent_fixture();q[key]=value;denied(lambda:approve(c,m,q))
c=setup();m,q=silent_fixture();m['sha256']='f'*64;q['sha256']=m['sha256'];denied(lambda:approve(c,m,q))
c=setup();m,q=silent_fixture();m['slug']='aip-2027-01-02-short-other';denied(lambda:approve(c,m,q))
c=setup();m,q=silent_fixture();m['format']='video';denied(lambda:approve(c,m,q))
# The exact owner-requested audio replacement remains additional to the regular pair.
c=setup()
for slug,fmt in [('aip-2027-01-01-short-cool-macbook','short'),('aip-2027-01-01-short-cool-macbook-audio','short'),('aip-2027-01-02-short-weekly','short'),('aip-2027-01-02-video-weekly','video')]:
 m,q=fixture(slug,fmt);approve(c,m,q);queue(c,m,1798880400000);passed+=1
m,q=fixture('aip-2027-01-01-short-cool-macbook-audio-extra');approve(c,m,q);denied(lambda:queue(c,m,1798880400000))
m,q=fixture('aip-2027-01-02-video-extra','video');approve(c,m,q);denied(lambda:queue(c,m,1798880400000))
m,q=fixture('aip-2027-01-09-short-following');approve(c,m,q);queue(c,m,1799485200000);passed+=1
print(json.dumps({'passed':passed,'failed':0,'scope':'credentialless isolated SQLite approval, immutability and weekly duplicate gates'}))
