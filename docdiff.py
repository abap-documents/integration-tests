"""Offline cross-format text and field comparison for local business documents."""
from pathlib import Path
from html.parser import HTMLParser
from xml.etree import ElementTree as ET
from decimal import Decimal
import argparse, difflib, html, json, re, subprocess, sys, tempfile, unicodedata, zipfile

# elements that stand on lines of their own: the text before and after is not one word
BLOCKS=set('address article aside blockquote caption dd div dl dt figcaption figure footer form h1 h2 h3 h4 h5 h6 header hr li main nav ol p pre section table tr ul'.split())

class Visible(HTMLParser):
    def __init__(self):
        super().__init__()
        self.data=[]
        self.hidden=0
        self.head=False
    def handle_starttag(self,tag,attrs):
        # </head> and <body> may be omitted: the head ends with the first element it cannot hold
        if tag=='head':self.head=True
        elif tag not in ('title','meta','link','style','script','base','noscript','template'):self.head=False
        if tag in ('script','style','title','template'): self.hidden+=1
        if tag=='br' or tag in BLOCKS:self.data.append('\n')
        if tag in ('td','th'):self.data.append(' ')
    def handle_endtag(self,tag):
        if tag=='head':self.head=False
        if tag in ('script','style','title','template'):self.hidden=max(0,self.hidden-1)
        if tag in BLOCKS:self.data.append('\n')
        if tag in ('td','th'):self.data.append(' ')
    def handle_data(self,data):
        if not self.hidden and not self.head:self.data.append(data)

def xml(data):
    if b'<!DOCTYPE' in data.replace(b'\0',b'').upper():raise ValueError('DTD unsupported')
    return ET.fromstring(data)

def word_text(paragraph):
    # tabs and line breaks separate words; <w:tabs> only defines the tab stops
    parts=[]
    stops=set(paragraph.iterfind('.//{*}tabs/{*}tab'))
    for node in paragraph.iter():
        if node in stops:continue
        name=node.tag.split('}')[-1]
        if name=='t':parts.append(node.text or '')
        elif name in ('tab','br','cr'):parts.append(' ')
    return ''.join(parts)

def odf_text(node):
    parts=[node.text or '']
    for child in node:
        parts.append(' ' if child.tag.split('}')[-1] in ('s','tab','line-break') else odf_text(child))
        parts.append(child.tail or '')
    return ''.join(parts)

def extract(path,ocr=None):
    f=Path(path).resolve()
    if not f.is_file() or f.stat().st_size>30_000_000:raise ValueError('File missing or exceeds 30 MB')
    ext=f.suffix.lower()
    def run(*cmd):
        return subprocess.check_output(cmd,encoding='utf-8',timeout=60)
    if ext=='.pdf':
        if not ocr:return run('pdftotext','-layout',f,'-')
        with tempfile.TemporaryDirectory() as tmp:
            info=run('pdfinfo',f)
            if int(re.search(r'^Pages:\s+(\d+)',info,re.M)[1])>50:raise ValueError('OCR limit 50 pages')
            run('pdftoppm','-scale-to','2200','-png',f,Path(tmp)/'scan')
            return '\n'.join(run('tesseract',p,'stdout','-l',ocr) for p in sorted(Path(tmp).glob('scan-*.png')))
    if ext in ('.jpg','.jpeg','.png','.tif','.tiff'):
        if not ocr:raise ValueError('Select --ocr with installed language')
        return run('tesseract',f,'stdout','-l',ocr)
    if ext in ('.odt','.docx','.xlsx'):
        with zipfile.ZipFile(f) as z:
            if len(z.infolist())>3000 or sum(i.file_size for i in z.infolist())>80_000_000:raise ValueError('Archive limit')
            if ext=='.xlsx':
                strings=[''.join(t.itertext()) for t in xml(z.read('xl/sharedStrings.xml'))] if 'xl/sharedStrings.xml' in z.namelist() else []
                rows=[]
                for name in sorted((n for n in z.namelist() if re.fullmatch(r'xl/worksheets/sheet\d+\.xml',n)),key=lambda n:int(re.search(r'\d+',n)[0])):
                    for row in xml(z.read(name)).findall('.//{*}row'):
                        values=[]
                        for c in row.findall('{*}c'):
                            v=c.findtext('{*}v','')
                            if c.get('t')=='s':v=strings[int(v)]
                            if c.get('t')=='inlineStr':v=''.join(c.itertext())
                            if c.find('{*}f') is not None and not v:raise ValueError('Missing stored formula result')
                            values.append(v)
                        rows.append(' '.join(values))
                return '\n'.join(rows)
            names=['content.xml'] if ext=='.odt' else sorted(n for n in z.namelist() if re.fullmatch(r'word/(document|header\d+|footer\d+)\.xml',n))
            # a heading of ODT is <text:h>
            tags,text=(('p','h'),odf_text) if ext=='.odt' else (('p',),word_text)
            return '\n'.join(text(p) for n in names for p in xml(z.read(n)).iter() if p.tag.split('}')[-1] in tags)
    if ext in ('.xml','.svg'):
        return '\n'.join(n.tag.split('}')[-1]+' '+n.text.strip() for n in xml(f.read_bytes()).iter() if n.text and n.text.strip())
    if ext in ('.htm','.html'):
        parser=Visible();parser.feed(f.read_text(encoding='utf-8-sig'));return ''.join(parser.data)
    if ext in ('.txt','.csv','.md','.json','.zpl'):return f.read_text(encoding='utf-8-sig')
    raise ValueError('Unsupported extension '+ext)

def normalize(text):
    return ' '.join(unicodedata.normalize('NFC',text).split())

def fields(text,path,profile):
    results={}
    for key,spec in profile.items():
        pattern=spec.get(Path(path).suffix.lower(),spec.get('pattern'))
        if not pattern:raise ValueError('No pattern for '+key)
        regex=re.compile(pattern,re.M|re.I)
        if regex.groups!=1:raise ValueError('One capture required per field')
        values=[]
        for m in regex.finditer(text):
            value=normalize(m[1] or '')
            if not value:raise ValueError('Empty field '+key)
            if spec.get('decimal'):
                sep=spec['decimal']
                if sep=='auto':sep=',' if value.rfind(',')>value.rfind('.') else '.'
                if sep not in (',','.') or not re.fullmatch(r'[+-]?\d+(?:'+re.escape(sep)+r'\d+)?',value):raise ValueError('Ambiguous number '+value)
                value=format(Decimal(value.replace(sep,'.')).quantize(Decimal('0.01')),'f')
            values.append(value)
        results[key]=values
    return results

def compare(files,profile=None,ocr=None):
    if len(files)<2:raise ValueError('Supply two or more files')
    texts=[extract(f,ocr) for f in files]
    if any(not normalize(t) for t in texts):raise ValueError('Empty text, consider OCR')
    differences=[]
    if profile is not None:
        if not profile:raise ValueError('Empty profile')
        rows=[fields(t,f,profile) for t,f in zip(texts,files)]
        for idx,row in enumerate(rows[1:],1):
            for key,expected in rows[0].items():
                actual=row[key]
                if not expected or actual!=expected:
                    differences.append(dict(file=Path(files[idx]).name,field=key,expected=expected,actual=actual))
    else:
        for i,t in enumerate(texts[1:],1):
            a=normalize(texts[0]).split();b=normalize(t).split()
            if a!=b:
                diff=difflib.unified_diff(a,b,n=3,lineterm='')
                differences.append(dict(file=Path(files[i]).name,diff=list(diff)))
    return differences

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('files',nargs='+')
    parser.add_argument('--profile',type=Path)
    parser.add_argument('--ocr')
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    # exit code 1 says that the documents differ
    try:args.out.mkdir(parents=True,exist_ok=False)
    except OSError as exc:parser.error('Use a new output folder: '+str(exc))
    report={'files':[Path(f).name for f in args.files],'mode':'fields' if args.profile else 'text','ocr':args.ocr}
    try:
        profile=json.loads(args.profile.read_text(encoding='utf-8')) if args.profile else None
        report['differences']=compare(args.files,profile,args.ocr)
        status=int(bool(report['differences']))
    except Exception as exc:
        report['error']=str(exc);status=2
    report['result']=['Equal','Different','Unreadable'][status]
    data=json.dumps(report,indent=2,ensure_ascii=False)
    (args.out/'report.json').write_text(data,encoding='utf-8')
    (args.out/'report.html').write_text('<!doctype html><meta charset="utf-8"><title>Comparison</title><style>body{font:16px system-ui;margin:4vw}pre{white-space:pre-wrap;overflow-wrap:anywhere}</style><h1>'+report['result']+'</h1><pre>'+html.escape(data)+'</pre>',encoding='utf-8')
    print(report['result']);return status
if __name__=='__main__':sys.exit(main())
