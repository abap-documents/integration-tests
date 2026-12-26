"""Compare trusted Studio summaries with their CII invoice. Requires Poppler."""
import html,json,re,subprocess,sys,zipfile
from decimal import Decimal
from pathlib import Path
from xml.etree import ElementTree as ET
from html.parser import HTMLParser

class Rows(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells=[]; self.text=[]; self.active=False
    def handle_starttag(self,tag,attrs):
        if tag in ('td','th'):
            self.active=True;self.cells.append('')
    def handle_endtag(self,tag):
        if tag in ('td','th'): self.active=False
    def handle_data(self,data):
        if self.active:self.cells[-1]+=data
        self.text.append(data)

def part(prefix,suffix):
    # not with_suffix: a document number can hold a point
    return prefix.with_name(prefix.name+suffix)

def read(prefix):
    xml=ET.parse(part(prefix,'.xml'))
    with zipfile.ZipFile(part(prefix,'.docx')) as word:
        doc=' '.join(ET.fromstring(word.read('word/document.xml')).itertext())
    pdf=subprocess.check_output(['pdftotext','-layout',part(prefix,'.pdf'),'-'],encoding='utf-8',timeout=60)
    parser=Rows();parser.feed(part(prefix,'.html').read_text(encoding='utf-8'))
    return xml,pdf,doc,parser

def compare(xml,pdf,doc,parser):
    errors=[]
    def check(field,a,b):
        if a!=b:errors.append(dict(field=field,expected=str(a),actual=str(b)))
    currency=xml.findtext('.//{*}InvoiceCurrencyCode')
    lines=xml.findall('.//{*}IncludedSupplyChainTradeLineItem')
    number=xml.findtext('.//{*}ExchangedDocument/{*}ID')
    buyer=xml.findtext('.//{*}BuyerTradeParty/{*}Name')
    total=xml.findtext('.//{*}DuePayableAmount')
    def norm(s):return ' '.join(s.split())
    expected=[]
    for i,line in enumerate(lines):
        name=line.findtext('.//{*}SpecifiedTradeProduct/{*}Name')
        amount=line.findtext('.//{*}LineTotalAmount')+' '+currency
        qty=Decimal(line.findtext('.//{*}BilledQuantity'))
        expected.append((line.findtext('.//{*}LineID'),norm(name),qty,amount))
        check('HTML '+str(i+1),[name,amount],parser.cells[i*2:i*2+2])
    check('HTML cells',len(lines)*2,len(parser.cells))
    for ext,text in [('PDF',pdf),('Word',doc),('HTML',' '.join(parser.text))]:
        text=norm(text)
        identity=norm(number+' / '+buyer)
        check(ext+' identity',True,bool(re.search(r'(?<!\S)'+re.escape(identity)+r'(?!\S)',text)))
        totals=re.findall(r'(?<!\S)Amount due (\S+ \S+)',text)
        check(ext+' total',[total+' '+currency],totals)
        if ext=='HTML':continue
        rows=re.findall(r'(?<!\S)x (\d+(?:\.\d+)?) (-?\d+(?:\.\d+)?) ([A-Z]{3})(?!\S)',text)
        check(ext+' row count',len(expected),len(rows))
        pos=0
        for line,name,qty,amount in expected:
            pattern=r'(?<!\S)'+re.escape(line+' '+name)+r' x (\d+(?:\.\d+)?) '+re.escape(amount)+r'(?!\S)'
            m=re.compile(pattern).search(text,pos)
            if not m:
                check(ext+' '+line,name+' / '+amount,'missing or changed')
                break
            if pos and text[pos:m.start()].strip():
                check(ext+' before '+line,'',text[pos:m.start()].strip())
            check(ext+' quantity '+line,qty,Decimal(m[1]))
            pos=m.end()
    return errors

def report(prefix):
    errors=compare(*read(prefix))
    part(prefix,'.diff.json').write_text(json.dumps(errors,indent=2),encoding='utf-8')
    part(prefix,'.diff.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><title>Comparison</title><h1>Comparison</h1><p>'+str(len(errors))+' differences</p><pre>'+html.escape(json.dumps(errors,indent=2,ensure_ascii=False))+'</pre></html>',encoding='utf-8')
    return errors

if __name__=='__main__':
    if len(sys.argv)!=2:sys.exit('Usage: python3 compare.py <folder>/<common file name without extension>')
    errors=report(Path(sys.argv[1]))
    if errors:sys.exit(str(errors[:4]))
