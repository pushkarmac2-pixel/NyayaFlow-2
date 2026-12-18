import pymupdf as pdf
for i,(day,q) in enumerate([('2026-01-10','The forensic report has been received.'),('2026-01-10','The forensic report is awaited.'),('2025-01-10','Witness examination is deferred.')]):
    d=pdf.open();p=d.new_page()
    p.insert_text((55,76),'NYAYAFLOW    /    TRAINING RECORD',fontsize=14,color=(.1,.3,.35))
    p.insert_text((55,142),'SIMULATED ORDER',fontsize=23,fontname='tiro')
    p.insert_text((55,200),'Case ID: '+('NF-2012-001' if i<2 else 'SCAN-100')+'\nFiled: 2012-01-05\nOrder date: '+day+'\n\n'+q+'\n\nFictional exercise only. Not an official court record.',fontsize=14,lineheight=1.8)
    if i==2:p.get_pixmap(matrix=pdf.Matrix(2,2)).save('samples/03-scan.png')
    else:d.save('samples/'+['01-received','02-conflict'][i]+'.pdf')
