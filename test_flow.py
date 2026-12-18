import os,tempfile
tmp=tempfile.TemporaryDirectory()
os.environ['NYAYA_DB']=tmp.name+'/test.db'
from app import *
init()
client=app.test_client()
def post(path,**kw):return client.post('/'+path,data=kw,headers={'X-Nyaya':'1'})
assert client.get('/data').status_code==401
assert post('login',pin=PIN).status_code==200
for path in sorted(Path('samples').glob('*')):
    def file():return (path.open('rb'),path.name)
    r=post('upload',file=file())
    print(path,r.status_code,r.json)
    a=r.json
    assert a['case'] and a['quote']
    a['ref']=a.pop('case')
    del a['warnings'],a['pages']
    assert post('save',file=file(),category='Civil',origin='Simulation',append='yes',**a).status_code==200
    assert post('upload',file=file()).status_code==400
    if '01-' in path.name:
        assert a['kind']=='Step completed'
        assert post('review',id=37,kind=a['kind'],note='checked').status_code==200
        assert post('ask',ref=a['ref'],q='report').json['hits'][0]['id']==37
    if '02-' in path.name:assert client.get('/data').json['items'][0]['status']=='Check conflict'
assert not post('ask',ref='SCAN-100',q='forensic').json['hits']
assert client.get('/page/37/1').status_code==200
print('PASS')
