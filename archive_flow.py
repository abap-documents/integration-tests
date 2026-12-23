"""Release a single immutable version to the local delivery preview."""
from pathlib import Path
import tempfile,sys,zipfile,json
sys.path.extend(['.repos/abap-document-archive','.repos/abap-output/worker'])
from archive import Archive
from preview import prepare
with tempfile.TemporaryDirectory() as work:
    path=Path(work)
    a=Archive(path/'archive.db')
    source=path/'test.zip'
    with zipfile.ZipFile(source,'w',zipfile.ZIP_DEFLATED) as z:
        for name in ['order','checks']:
            z.writestr(name+'.json',json.dumps(dict(number='DEMO-42',kind='INVOICE',currency='EUR')))
        z.write('results/order.pdf','DEMO-42.pdf')
        z.write('results/order.xml','DEMO-42.xml')
        for n in range(32):
            z.writestr('extras/'+str(n),bytes(400000))
    key=('DEMO-42',*a.store('DEMO-42',source.read_bytes(),'author'))
    a.record(*key,'reviewer','approve')
    approved=path/'approved.zip'
    approved.write_bytes(a.record(*key,'operator','issue'))
    assert prepare(approved,path/'out')[-1]==('message','accepted')
    a.export(*key,path/'audit.zip')
    a.record(*key,'operator','cancel')
    a.db.close()
