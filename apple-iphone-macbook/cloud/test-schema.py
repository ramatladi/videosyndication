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
print(json.dumps({'passed':passed,'failed':0,'scope':'credentialless isolated SQLite approval, immutability and weekly duplicate gates'}))
