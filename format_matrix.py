"""Read each scaled order independently and compare positions and totals."""
from pathlib import Path
import subprocess as sp,zipfile,xml.etree.ElementTree as ET
for n in (1,10,30,100):
    prefix=Path('results')/('lines-'+str(n))
    gross=(1605*((n+1)//2)+1785*(n//2))/100
    xml=ET.parse(prefix.with_suffix('.xml'))
    assert len(xml.findall('.//{*}IncludedSupplyChainTradeLineItem'))==n
    assert float(xml.findtext('.//{*}DuePayableAmount'))==gross
    with zipfile.ZipFile(prefix.with_suffix('.docx')) as word:
        doc=' '.join(ET.fromstring(word.read('word/document.xml')).itertext())
    pdf=sp.check_output(['pdftotext',prefix.with_suffix('.pdf'),'-'],text=True)
    html=prefix.with_suffix('.html').read_text()
    for data in [doc,pdf,html]:
        assert f'{gross:.2f}' in data and f'Pumpe {n}' in data,(n,data[-200:])
        assert data.count('Pumpe ')==n,(n,data.count('Pumpe '))
    assert all(p.strip() for p in pdf.rstrip().split('\f'))
    ET.parse(prefix.with_suffix('.svg'))
    assert xml.findtext('.//{*}ExchangedDocument/{*}ID') in prefix.with_suffix('.zpl').read_text()
