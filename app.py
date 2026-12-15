import random, json, sqlite3, os, hashlib, secrets, urllib.request, re
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import DBSCAN
from sklearn.metrics.pairwise import cosine_similarity
from disagreement import compare
from calibration import predict, evaluate
ROOT=Path(__file__).parent
DB=ROOT/'biosolve.db'
SEED=[('How can I remove 50 Hz interference from ECG signals?', 'Biomedical Signal Processing', 'ECG recordings contain power-line noise. What preprocessing methods can reduce interference while preserving the QRS complex?', ['Use a 50 Hz notch filter to remove power-line interference.', 'Apply a narrow band-stop filter at 50 Hz to suppress mains interference.', 'Use wavelet denoising to reduce noise while preserving signal features.', 'Wavelet thresholding can suppress noise in ECG recordings.', 'Use a 50 Hz notch filter to suppress power-line interference in ECG recordings.', 'Use wavelet denoising to reduce ECG noise and preserve signal features.', 'Do not use a notch filter; evaluate adaptive cancellation instead.']), ('How can EEG eye-blink artifacts be reduced?', 'Biomedical Signal Processing', 'Compare methods for removing ocular artifacts from multichannel EEG.', ['Use independent component analysis to identify ocular components.', 'ICA can isolate eye-blink artifacts from multichannel EEG.', 'Use regression with an EOG reference channel.', 'Use independent component analysis to isolate ocular artifacts from multichannel EEG.', 'Use regression with an EOG reference channel to reduce eye-blink artifacts.', 'Apply regression with an EOG reference channel to estimate ocular contamination.', 'Do not use ICA when too few channels are available; evaluate EOG regression.']), ('How can MRI image noise be reduced?', 'Medical Imaging', 'Compare image denoising methods without losing edges.', ['Apply non-local means denoising.', 'Use a median filter for impulse noise.', 'Apply non-local means denoising to reduce MRI noise while preserving edges.', 'Use non-local means denoising for MRI image noise reduction.', 'Use a median filter for impulse noise in MRI images.', 'Apply a median filter for impulse noise and test edge preservation.', 'Do not use a median filter for non-impulsive noise; evaluate wavelet denoising.'])]
DEMO_REFERENCES={'How can I remove 50 Hz interference from ECG signals?': 'Use a 50 Hz notch filter as a narrow-band baseline. Compare it with wavelet denoising on synthetic ECG with known clean reference; measure residual interference and QRS distortion.', 'How can EEG eye-blink artifacts be reduced?': 'Use independent component analysis for multichannel EEG when adequate channels are available. Compare with EOG regression using artifact attenuation and preservation of neural activity.', 'How can MRI image noise be reduced?': 'Apply non-local means denoising as a baseline for MRI. Use a median filter only for simulated impulse noise; compare against the clean reference using SSIM and edge preservation.'}
from practical_cases import CASES
from evidence_seed import evidence_for
SEED.extend((t,c,b,a) for t,c,b,a,r,m,o,q in CASES)
DEMO_REFERENCES.update({t:r for t,c,b,a,r,m,o,q in CASES})
PRACTICAL_METADATA={t:(m,o,q) for t,c,b,a,r,m,o,q in CASES}
# Curated synthetic scenarios, with one deliberately weak recommendation per case.
counts=[5,6,7,5,6,7]
weak=["Use a moving average across the entire QRS complex without checking waveform distortion.","Discard every high-amplitude EEG segment without checking whether it contains neural activity.","Use aggressive smoothing on every MRI image without checking edge loss.","Always report the strongest spectral peak as heart rate without checking motion interference.","Average all motion-corrupted bench measurements without checking the simulator reference.","Use one fixed acceleration threshold for every walking speed without validation."]
SEED=[(t,c,b,a[:n-2]+[a[-1],weak[i]]) for i,(t,c,b,a) in enumerate(SEED) for n in [counts[i]]]
RETIRED_TITLES={SEED[0][0], SEED[1][0]}
SEED=SEED[2:]
for title in RETIRED_TITLES: DEMO_REFERENCES.pop(title,None)
def support(rows):
 n=len(rows)
 if not n:return None
 a=sum(r['label']=='Shared recommendation' for r in rows)/n
 d=sum(r['label']=='Potential disagreement' for r in rows)/n
 u=1-a-d
 # Conservative heuristic; uncertainty receives no positive credit.
 raw=a*(1-d)
 return {'score':round(100*predict(raw)), 'raw_score':round(100*raw), 'calibration':evaluate(), 'agreement':round(100*a), 'disagreement':round(100*d), 'uncertain':round(100*u), 'count':n}
def conn():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; c.execute('PRAGMA foreign_keys=ON'); return c
def init():
 with conn() as c:
  c.executescript('''CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,name TEXT UNIQUE COLLATE NOCASE,password TEXT); CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY,user_id INTEGER REFERENCES users(id)); CREATE TABLE IF NOT EXISTS problems(id INTEGER PRIMARY KEY,title TEXT,category TEXT,body TEXT,author TEXT); CREATE TABLE IF NOT EXISTS answers(id INTEGER PRIMARY KEY,problem_id INTEGER REFERENCES problems(id),body TEXT,author TEXT); CREATE TABLE IF NOT EXISTS votes(answer_id INTEGER REFERENCES answers(id),user_id INTEGER REFERENCES users(id),value INTEGER,PRIMARY KEY(answer_id,user_id)); CREATE TABLE IF NOT EXISTS comments(id INTEGER PRIMARY KEY,problem_id INTEGER REFERENCES problems(id),body TEXT,author TEXT);''')
  for table, fields in [('problems',['model','readouts','requested','constraints','supporting_reference','archived']),('answers',['evidence','uncertainty','demo_up','demo_down','evidence_type','evidence_reference','reasoning'])]:
   existing={r[1] for r in c.execute('PRAGMA table_info('+table+')')}
   for field in fields:
    if field not in existing:c.execute(f"ALTER TABLE {table} ADD COLUMN {field} TEXT DEFAULT ''")
  c.execute('CREATE TABLE IF NOT EXISTS saved(user_id INTEGER,problem_id INTEGER,PRIMARY KEY(user_id,problem_id))')
  columns={r[1] for r in c.execute('PRAGMA table_info(users)')}
  if 'contact' not in columns: c.execute('ALTER TABLE users ADD COLUMN contact TEXT')
  c.execute('CREATE UNIQUE INDEX IF NOT EXISTS users_contact_unique ON users(contact)')
  for title in RETIRED_TITLES:
   c.execute("UPDATE problems SET archived='1' WHERE title=? AND author='Demo dataset'",(title,))
  for title,cat,body,answers in SEED:
   row=c.execute("SELECT id FROM problems WHERE title=? AND author='Demo dataset'",(title,)).fetchone()
   pid=row[0] if row else c.execute('INSERT INTO problems(title,category,body,author) VALUES(?,?,?,?)',(title,cat,body,'Demo dataset')).lastrowid
   if title in PRACTICAL_METADATA:
    c.execute("UPDATE problems SET model=?,readouts=?,requested=? WHERE id=? AND author='Demo dataset'",(*PRACTICAL_METADATA[title],pid))
   # Retire only obsolete synthetic answers on demo cases, preserving user submissions.
   for old in c.execute("SELECT id,body FROM answers WHERE problem_id=? AND author GLOB 'Demo contributor [0-9]*'",(pid,)).fetchall():
    if old['body'] not in answers:
     c.execute('DELETE FROM votes WHERE answer_id=?',(old['id'],)); c.execute('DELETE FROM answers WHERE id=?',(old['id'],))
   for i,a in enumerate(answers):
    row=c.execute("SELECT id FROM answers WHERE problem_id=? AND body=? AND author GLOB 'Demo contributor [0-9]*'",(pid,a)).fetchone()
    aid=row[0] if row else c.execute('INSERT INTO answers(problem_id,body,author) VALUES(?,?,?)',(pid,a,f'Demo contributor {i+1}')).lastrowid
    rng=random.Random(title+a)
    # Conditional alternatives are legitimate, not automatically wrong.
    if i==len(answers)-1: up,down=rng.randint(1,8),rng.randint(15,40)
    elif i==len(answers)-2: up,down=rng.randint(12,35),rng.randint(2,10)
    else: up,down=rng.randint(30,100),rng.randint(0,9)
    c.execute('UPDATE answers SET demo_up=?,demo_down=? WHERE id=?',(up,down,aid))
    c.execute("UPDATE answers SET evidence_type=?,evidence_reference=?,evidence=?,reasoning=?,uncertainty=? WHERE id=? AND author GLOB 'Demo contributor [0-9]*'",(*evidence_for(title,a,i),aid))

def normalize_contact(value):
 value=value.strip()
 if re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+",value) and len(value)<=254: return value.lower()
 phone=re.sub(r"[ ()-]","",value)
 if re.fullmatch(r"[6-9]\d{9}",phone): phone='+91'+phone
 if re.fullmatch(r"\+[1-9]\d{7,14}",phone): return phone
 raise ValueError('Enter a valid email or phone number (include country code for international numbers).')
def password(p,salt): return hashlib.pbkdf2_hmac('sha256',p.encode(),bytes.fromhex(salt),200000).hex()
MODEL=None
def cluster(answers):
 global MODEL
 texts=[a['body'] for a in answers]
 if not texts:return {'method':'No answers','groups':[]}
 if os.getenv('BIOSOLVE_EMBEDDINGS')=='semantic':
  from sentence_transformers import SentenceTransformer
  if MODEL is None: MODEL=SentenceTransformer('all-MiniLM-L6-v2')
  vectors=MODEL.encode(texts,normalize_embeddings=True); method='Sentence Transformer • cosine similarity'; eps=.35
 else:
  vectors=TfidfVectorizer(stop_words='english',ngram_range=(1,2),token_pattern=r'(?u)\b\w+\b').fit_transform([t+' token' for t in texts]); method='TF-IDF baseline • cosine similarity'; eps=.60
 sim=cosine_similarity(vectors); dist=(1-sim).clip(0,2); import numpy as np; np.fill_diagonal(dist,0)
 labels=DBSCAN(eps=eps,min_samples=2,metric='precomputed').fit_predict(dist)
 groups=[]
 for label in sorted(set(labels)):
  ids=[i for i,l in enumerate(labels) if l==label]; groups.append({'label':'Unclustered answers' if label==-1 else f'Solution cluster {label+1}','answers':[answers[i] for i in ids]})
 return {'method':method,'groups':groups,'similarity':sim.round(3).tolist(),'answer_order':[a.get('id',i+1) for i,a in enumerate(answers)]}
def generate(p):
 key=os.getenv('OPENAI_API_KEY')
 if not key:
  if p['title'] in DEMO_REFERENCES:return {'mode':'Curated reference · offline (not live AI)','answer':DEMO_REFERENCES[p['title']]}
  return {'mode':'AI not configured','answer':'Set OPENAI_API_KEY to generate a live answer for this problem.'}
 req=urllib.request.Request('https://api.openai.com/v1/chat/completions',data=json.dumps({'model':os.getenv('OPENAI_MODEL','gpt-4.1-mini'),'messages':[{'role':'system','content':'Provide educational biomedical engineering guidance, not clinical advice. State assumptions, limitations and an evaluation method. Do not invent citations.'},{'role':'user','content':p['title']+'\n'+p['body']}]}).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
 with urllib.request.urlopen(req,timeout=35) as r: return {'mode':'Live AI • unverified','answer':json.load(r)['choices'][0]['message']['content']}
# Seed identities are fictional display handles; internal provenance is preserved.
SAMPLE_HANDLES = ('@ananya_bio','@rahul_signal','@meera_lab','@arjun_medtech','@kavya_research','@vikram_sensors','@neha_imaging')
def public_data(value):
 if isinstance(value,list): return [public_data(v) for v in value]
 if not isinstance(value,dict): return value
 out={k:public_data(v) for k,v in value.items()}
 author=out.get('author','')
 if isinstance(author,str):
  m=re.fullmatch(r'Demo contributor (\d+)',author)
  if m:
   out['author']=SAMPLE_HANDLES[(int(m[1])-1)%len(SAMPLE_HANDLES)]
   out['sample_profile']=True
  elif author=='Demo dataset':
   out['author']='@biosolve_cases'; out['sample_profile']=True
 return out
class Handler(BaseHTTPRequestHandler):
 def send(self,data,status=200):
  b=json.dumps(public_data(data)).encode(); self.send_response(status); self.send_header('Content-Type','application/json'); self.end_headers(); self.wfile.write(b)
 def user(self,c):
  token=self.headers.get('Authorization','').removeprefix('Bearer '); return c.execute('SELECT users.* FROM sessions JOIN users ON users.id=sessions.user_id WHERE token=?',(token,)).fetchone()
 def do_GET(self):
  path=urlparse(self.path).path
  if path in ['/','/style.css','/app.js']:
   f=ROOT/'static'/({'/':'index.html'}.get(path,path[1:])); self.send_response(200); self.send_header('Content-Type',{'/':'text/html; charset=utf-8','/style.css':'text/css','/app.js':'application/javascript'}[path]); self.end_headers(); self.wfile.write(f.read_bytes()); return
  try:
   with conn() as c:
    if path.startswith('/api/'):
     u=self.user(c)
     if not u:return self.send({'error':'Sign in first'},401)
     if path=='/api/session':return self.send({'name':u['name']})
    if path=='/api/saved':return self.send([r[0] for r in c.execute("SELECT problem_id FROM saved WHERE user_id=? AND problem_id IN (SELECT id FROM problems WHERE COALESCE(archived,0)!='1')",(u['id'],))])
    if path=='/api/problems': return self.send([dict(r) for r in c.execute('SELECT p.*, (SELECT COUNT(*) FROM answers a WHERE a.problem_id=p.id) AS answer_count FROM problems p WHERE COALESCE(p.archived,0)!="1" ORDER BY id DESC')])
    m=re.fullmatch(r'/api/problems/(\d+)(/clusters)?',path)
    if m:
     pid=int(m[1]); p=c.execute('SELECT * FROM problems WHERE id=? AND COALESCE(archived,0)!="1"',(pid,)).fetchone()
     if not p:return self.send({'error':'Problem not found'},404)
     answers=[dict(r) for r in c.execute('SELECT a.*, COALESCE((SELECT SUM(value) FROM votes WHERE answer_id=a.id),0)+CAST(COALESCE(a.demo_up,0) AS INTEGER)-CAST(COALESCE(a.demo_down,0) AS INTEGER) AS score, CAST(COALESCE(a.demo_up,0) AS INTEGER)+COALESCE((SELECT COUNT(*) FROM votes WHERE answer_id=a.id AND value=1),0) AS upvotes, CAST(COALESCE(a.demo_down,0) AS INTEGER)+COALESCE((SELECT COUNT(*) FROM votes WHERE answer_id=a.id AND value=-1),0) AS downvotes FROM answers a WHERE problem_id=? ORDER BY score DESC,id',(pid,))]
     if m[2]:return self.send(cluster(answers))
     return self.send({'problem':dict(p),'answers':answers,'comments':[dict(r) for r in c.execute('SELECT * FROM comments WHERE problem_id=?',(pid,))]})
   self.send({'error':'Not found'},404)
  except Exception as e:self.send({'error':str(e)},500)
 def do_POST(self):
  try:
   n=int(self.headers.get('Content-Length',0)); assert n<=30000,'Request too large'; d=json.loads(self.rfile.read(n)); path=urlparse(self.path).path
   with conn() as c:
    if path in ['/api/register','/api/login']:
     pw=d['password']; assert isinstance(pw,str) and 6<=len(pw)<=256,'Password must contain 6–256 characters'
     identifier=d.get('identifier',d.get('name','')).strip()
     if path.endswith('register'):
      name=d.get('name','').strip(); assert 2<=len(name)<=40,'Display name: 2–40 characters'
      assert '@' not in name and not re.fullmatch(r'[+\d ()-]+',name),'Choose a display name, not a phone number or email'
      contact=normalize_contact(identifier)
      salt=secrets.token_hex(16); uid=c.execute('INSERT INTO users(name,password,contact) VALUES(?,?,?)',(name,salt+':'+password(pw,salt),contact)).lastrowid
     else:
      try: contact=normalize_contact(identifier)
      except ValueError: contact=None
      if contact: u=c.execute('SELECT * FROM users WHERE contact=?',(contact,)).fetchone()
      else: u=c.execute('SELECT * FROM users WHERE name=?',(identifier,)).fetchone()
      if not u: return self.send({'error':'Invalid credentials'},401)
      salt,h=u['password'].split(':')
      if not secrets.compare_digest(h,password(pw,salt)): return self.send({'error':'Invalid credentials'},401)
      uid=u['id']; name=u['name']
     token=secrets.token_urlsafe(32); c.execute('INSERT INTO sessions VALUES(?,?)',(token,uid)); c.commit(); return self.send({'token':token,'name':name})
    u=self.user(c)
    if not u:return self.send({'error':'Sign in first'},401)
    if path=='/api/logout':
     c.execute('DELETE FROM sessions WHERE token=?',(self.headers.get('Authorization','').removeprefix('Bearer '),)); return self.send({'ok':True})
    if path=='/api/save':
     pid=int(d['id']); assert c.execute('SELECT 1 FROM problems WHERE id=?',(pid,)).fetchone(),'Case not found'
     if d.get('saved'):c.execute('INSERT OR IGNORE INTO saved VALUES(?,?)',(u['id'],pid))
     else:c.execute('DELETE FROM saved WHERE user_id=? AND problem_id=?',(u['id'],pid))
     return self.send({'ok':True})
    if path=='/api/disagreement':
     p=c.execute('SELECT * FROM problems WHERE id=? AND COALESCE(archived,0)!="1"',(int(d['id']),)).fetchone(); assert p,'Problem not found'
     reference=generate(p)
     if reference['mode']=='AI not configured':return self.send({'error':'Configure OPENAI_API_KEY for this problem, or use a sample research case.'},400)
     answers=[dict(r) for r in c.execute('SELECT * FROM answers WHERE problem_id=? ORDER BY id',(p['id'],))]
     all_answers=answers[:]
     if d.get('selected') is not None:
      selected={int(i) for i in d['selected']}; answers=[a for a in answers if a['id'] in selected]
     model=None
     if os.getenv('BIOSOLVE_EMBEDDINGS')=='semantic':
      global MODEL
      from sentence_transformers import SentenceTransformer
      if MODEL is None: MODEL=SentenceTransformer('all-MiniLM-L6-v2')
      model=MODEL
     return self.send({'reference':reference,**compare(reference['answer'],answers,model),'support':support(compare(reference['answer'],all_answers,model)['rows'])})
    if path=='/api/ai':
     p=c.execute('SELECT * FROM problems WHERE id=? AND COALESCE(archived,0)!="1"',(int(d['id']),)).fetchone(); assert p,'Problem not found'; return self.send(generate(p))
    u=self.user(c)
    if not u:return self.send({'error':'Sign in first'},401)
    if path=='/api/problems':
     title=d['title'].strip(); body=d['body'].strip(); assert title and body,'Fill all fields'; pid=c.execute('INSERT INTO problems(title,category,body,author) VALUES(?,?,?,?)',(title,d['category'],body,u['name'])).lastrowid; c.execute('UPDATE problems SET model=?,readouts=?,requested=?,constraints=?,supporting_reference=? WHERE id=?',tuple(str(d.get(k,''))[:3000] for k in ['model','readouts','requested','constraints','supporting_reference'])+(pid,)); return self.send({'id':pid})
    if path in ['/api/answers','/api/comments']:
     body=d['body'].strip(); assert body,'Enter text'
     if path.endswith('answers'):
      kind=str(d.get('evidence_type','')).strip(); ref=str(d.get('evidence_reference','')).strip(); evidence=str(d.get('evidence','')).strip(); reasoning=str(d.get('reasoning','')).strip(); uncertainty=str(d.get('uncertainty','')).strip()
      if kind not in ['publication','experiment','dataset','technical documentation'] or not all(10<=len(x)<=3000 for x in [ref,evidence,reasoning,uncertainty]): return self.send({'error':'Provide evidence type, reference, relevance, reasoning and limitations (10–3000 characters each).'},400)
     table='answers' if path.endswith('answers') else 'comments'; cur=c.execute(f'INSERT INTO {table}(problem_id,body,author) VALUES(?,?,?)',(int(d['id']),body,u['name']));
     if table=='answers':c.execute('UPDATE answers SET evidence=?,uncertainty=?,evidence_type=?,evidence_reference=?,reasoning=? WHERE id=?',(evidence,uncertainty,kind,ref,reasoning,cur.lastrowid))
     return self.send({'ok':True})
    if path=='/api/vote':
     value=int(d['value']); assert value in [-1,0,1],'Invalid vote'; c.execute('INSERT INTO votes VALUES(?,?,?) ON CONFLICT(answer_id,user_id) DO UPDATE SET value=excluded.value',(int(d['id']),u['id'],value)); return self.send({'ok':True})
   self.send({'error':'Not found'},404)
  except sqlite3.IntegrityError:self.send({'error':'Duplicate account or invalid record'},400)
  except Exception as e:self.send({'error':str(e)},400)
if __name__ == '__main__':
    import os
    init()
    port = int(os.environ.get("PORT", 8000))
    print(f"BioSolve AI running on port {port}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
