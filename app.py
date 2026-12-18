from flask import Flask,request,session,jsonify,send_from_directory,Response
from engine import *
import sqlite3,secrets,hashlib,threading,webbrowser,socket
from pathlib import Path
app=Flask(__name__)
app.config.update(SECRET_KEY=secrets.token_hex(32),MAX_CONTENT_LENGTH=12*1024*1024,SESSION_COOKIE_SAMESITE='Strict')
PIN=secrets.token_hex(4)
DB=os.getenv('NYAYA_DB','register.sqlite')
def db():
    c=sqlite3.connect(DB)
    c.row_factory=sqlite3.Row
    return c
def log(c,action):
    c.execute("insert into audit(action) values(?)",(action,))
def init():
    with db() as c:
        c.executescript('''create table if not exists cases(ref text primary key,filed text,category text,origin text);
        create table if not exists docs(id integer primary key,ref text,day text,kind text,page int,quote text,pages text,raw blob,digest text unique,verified int,urgent int,note text);
        create table if not exists audit(id integer primary key,stamp text default current_timestamp,action text);''')
        if c.execute('select count(*) from cases').fetchone()[0]:return
        for i in range(36):
            cat=['Civil','Criminal','Civil','Commercial'][i%4]
            filed=f'{2012+i%13}-{1+i%12:02}-05'
            ref=f'NF-{filed[:4]}-{i+1:03}'
            c.execute('insert into cases values(?,?,?,?)',(ref,filed,cat,'Simulation'))
            k=[0,1,2,3,4,5,0,1,0,2,5,6][i%12]
            q=['Forensic report is awaited.','Witness examination is deferred.','Required documents are missing.','Proceedings are stayed.','Matter adjourned for instructions.','The report has been received.','The matter was mentioned.'][k]
            day=f'2025-{i%12+1:02}-14'
            text=f'SIMULATED ORDER • Case ID: {ref}\nFiled: {filed}\nOrder date: {day}\n{q}'
            c.execute('insert into docs(ref,day,kind,page,quote,pages,verified,urgent,note) values(?,?,?,?,?,?,?,?,?)',(ref,day,list(labels)[k],1,q,json.dumps([text]),int(i%5!=4),0,'Synthetic fixture'))
        log(c,'Initialized 36 fictional records')
@app.before_request
def guard():
    if request.method=='POST' and request.headers.get('X-Nyaya')!='1':return 'Forbidden',403
    if request.path not in ('/','/login') and not request.path.startswith('/static/') and not session.get('ok'):return jsonify(error='Sign in again'),401
@app.after_request
def safe(r):
    r.headers.update({'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY','Referrer-Policy':'no-referrer'})
    return r
@app.errorhandler(ValueError)
def invalid(e):return jsonify(error=str(e)),400
@app.get('/')
def home():return send_from_directory('static','index.html')
@app.post('/login')
def login():
    if not secrets.compare_digest(request.form['pin'].strip().encode(),PIN.encode()):raise ValueError('Check the code in Terminal.')
    session['ok']=True
    return {}
@app.post('/logout')
def logout():session.clear();return {}
def docs(c,ref):
    return [dict(dict(r),pages=json.loads(r['pages'])) for r in c.execute('select id,ref,day,kind,page,quote,pages,verified,urgent,note,raw is not null as scan from docs where ref=? order by day desc,id desc',(ref,))]
@app.get('/data')
def data():
    with db() as c:
        items=[]
        for r in c.execute('select * from cases order by filed'):
            d=docs(c,r['ref']); a=d[0]
            conflict=any(x['day']==a['day'] and x['kind']!=a['kind'] for x in d)
            status='Check conflict' if conflict else 'Verify' if not all(x['verified'] for x in d) or a['kind']=='Unknown' else 'Reviewed'
            items.append(dict(dict(r),day=a['day'],kind=a['kind'],status=status,urgent=any(x['urgent'] for x in d),count=len(d)))
        return dict(items=items,labels=labels,audit=[dict(x) for x in c.execute('select * from audit order by id desc limit 300')],cloud=bool(os.getenv('GEMINI_API_KEY') and os.getenv('GEMINI_MODEL')))
@app.get('/docs')
def detail():
    with db() as c:return jsonify(docs(c,request.args['ref']))
@app.get('/page/<int:id>/<int:n>')
def image(id,n):
    with db() as c:
        r=c.execute('select raw from docs where id=?',(id,)).fetchone()
        if not r or not r[0]:return '',404
        with pdf.open(stream=r[0]) as d:
            p=d[n-1]
            return Response(p.get_pixmap(matrix=pdf.Matrix(1250/p.rect.width,1250/p.rect.width)).tobytes(),mimetype='image/png')
@app.post('/upload')
def upload():
    f=request.form;raw=request.files['file'].read()
    if not raw.startswith((b'%PDF',b'\x89PNG',b'\xff\xd8')):raise ValueError('Choose PDF, JPG or PNG.')
    h=hashlib.sha256(raw).hexdigest()
    with db() as c:
        if c.execute('select 1 from docs where digest=?',(h,)).fetchone():raise ValueError('Already imported. Duplicate blocked.')
        try:pages,w=read(raw,'eng+hin' if f.get('hindi') else 'eng')
        except ValueError:raise
        except Exception:raise ValueError('Cannot read file.')
        a,w2=extract(pages,bool(f.get('cloud')))
        return dict(**a,pages=pages,warnings=w+w2,hash=h)
@app.post('/save')
def save():
    f=request.form;ref=f['ref'].upper().strip()
    if not re.fullmatch('[A-Z0-9/-]{3,48}',ref):raise ValueError('Check case ID.')
    day=date.fromisoformat(f['day']); filed=date.fromisoformat(f['filed'])
    if not filed<=day<=date.today():raise ValueError('Check filing and order dates.')
    raw=request.files['file'].read();h=hashlib.sha256(raw).hexdigest()
    if h!=f['hash']:raise ValueError('File changed. Start again.')
    pages,_=read(raw,'eng+hin' if f.get('hindi') else 'eng')
    n=int(f['page']); q=f['quote'].strip()
    if not 1<=n<=len(pages) or not q or q not in pages[n-1] or f['kind'] not in labels:raise ValueError('Paste an exact excerpt from the selected page.')
    with db() as c:
        c.execute('begin immediate')
        old=c.execute('select * from cases where ref=?',(ref,)).fetchone()
        if old and (old['filed']!=f['filed'] or old['category']!=f['category'] or not f.get('append')):raise ValueError('Existing ID: confirm append, same filing date and category.')
        if c.execute('select 1 from docs where digest=?',(h,)).fetchone():raise ValueError('Duplicate.')
        if not old:c.execute('insert into cases values(?,?,?,?)',(ref,filed,f['category'],f['origin']))
        c.execute('insert into docs(ref,day,kind,page,quote,pages,raw,digest,verified,urgent,note) values(?,?,?,?,?,?,?,?,0,0,?)',(ref,day,f['kind'],n,q,json.dumps(pages),raw,h,'Awaiting review'))
        log(c,'Imported '+ref+' · '+str(day)+' · '+h[:10])
    return dict(ref=ref)
@app.post('/review')
def review():
    f=request.form
    with db() as c:
        r=c.execute('select * from docs where id=?',(f['id'],)).fetchone()
        if not r or not f['note'].strip() or f['kind'] not in labels:raise ValueError('Review note required.')
        u=int(bool(f.get('urgent')))
        c.execute('update docs set verified=1,kind=?,urgent=?,note=? where id=?',(f['kind'],u,f['note'],r['id']))
        log(c,f"{r['ref']} · #{r['id']} {r['kind']} → {f['kind']} · urgency {u} · "+f['note'])
    return {}
@app.post('/ask')
def ask():
    f=request.form
    with db() as c:rows=docs(c,f['ref'])
    hits=retrieve(rows,f['q'])
    if not hits and f.get('cloud'):
        for r in rows:
            for i, page in enumerate(r['pages'], 1):
                if page.strip():
                    hits.append(dict(
                        day=r['day'],
                        id=r['id'],
                        page=i,
                        text=page[:2000],
                        score=0
                    ))
                if len(hits)>=5:
                    break
            if len(hits)>=5:
                break
    answer='Local search · newest matching passages first. Check later orders for changes.' if hits else 'No matching passage found. Check the source records.'
    if hits and f.get('cloud'):
        o=llm('Answer only from these dated passages. Cite [1] etc. Note conflicts, missing facts and limits. Return {"answer":"..."}. '+json.dumps([f['q'],hits]))
        answer='AI draft · verify against excerpts: '+str(o.get('answer','No supported answer.'))
    return dict(answer=answer,hits=hits)
if __name__=='__main__':
    init()
    with socket.socket() as s:
        s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    url=f'http://127.0.0.1:{port}'
    print('\nNyayaFlow • '+url+'   Sign-in code: '+PIN+'\n',flush=True)
    threading.Timer(1,lambda:webbrowser.open(url)).start()
    app.run('127.0.0.1',port,debug=False)
