"""Small diagnostic, not a population estimate."""
from engine import *
from pathlib import Path
checks=[('Forensic report is awaited.',0),('Witness examination deferred.',1),('Documents are missing.',2),('Proceedings are stayed.',3),('Adjourned by consent.',4),('The report has been received.',5),('The witness did not attend.',1),('The report has not yet arrived.',0),('गवाह अनुपस्थित',1),('The examination of PW1 remains incomplete.',1)]
correct=0
for text,target in checks:
    guess=extract([text])[0]['kind']
    expected=list(labels)[target]
    correct+=guess==expected
    print('OK' if guess==expected else 'MISS',text,'=>',guess,'expected:',expected)
print('Local rule matches:',correct,'/',len(checks))
for path in sorted(Path('samples').glob('*')):
    pages,_=read(path.read_bytes(),'eng')
    a,_=extract(pages)
    print(path.name, a['case'], a['kind'], 'verbatim match:',bool(a['quote']) and a['quote'] in pages[a['page']-1])
