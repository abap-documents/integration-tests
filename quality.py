from compare import read,compare,report,Path,json
import subprocess
for n in (1,10,30,100,1000):
    p=Path('results/lines-'+str(n))
    errors=report(p)
    assert not errors,errors[:4]
    xml,pdf,doc,parser=read(p)
    if n==1:
        for index,text in enumerate((pdf,doc)):
            for bad in (text.replace('16.05','116.05'),text+' 2 Pumpe 2 x 1.500000 15.00 EUR',
                        text.replace('Pumpe 1','Pumpe 11'),text.replace('1.500000','2.500000'),
                        text.replace('RE-2027-0100','RE-2027-01001')):
                values=[pdf,doc]
                values[index]=bad
                assert bad!=text and compare(xml,*values,parser),bad
    for target in ('pdf','word','html','xml'):
        if target=='html':parser.cells[0]='Changed'
        if target=='xml':xml.find('.//{*}BilledQuantity').text='2'
        assert compare(xml,pdf.replace('Pumpe','Changed',1) if target=='pdf' else pdf,
                       doc.replace('Pumpe','Changed',1) if target=='word' else doc,parser),target
        if target=='html':parser.cells[0]='Pumpe 1'
subprocess.run(['libreoffice','--headless','--convert-to','pdf','--outdir','results','results/lines-100.diff.html'],check=True,timeout=60)
assert Path('results/lines-100.diff.pdf').read_bytes().startswith(b'%PDF')
for x in json.loads(Path('results/performance.json').read_text()):
    budget={1:300,10:400,30:600,100:1300,1000:30000,10000:3000}[x['count']]
    if x['median_ms']>budget:raise AssertionError(('Median exceeds',budget,'ms',x))
