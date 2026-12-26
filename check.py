"""Reproduce the pinned installation in a disposable directory with Node 22."""
from pathlib import Path
import concurrent.futures, json, re, subprocess, shutil, sys, zipfile
import xml.etree.ElementTree as ET
import jsonc

def run(*args, cwd='.'):
    subprocess.run(args,cwd=cwd,check=True)

def read(path):
    return json.loads(Path(path).read_text())

def fetch(pair):
    name,entry=pair
    assert re.fullmatch('[a-zA-Z0-9-]+',name)
    sha=entry.get('sha') or entry['commit']
    assert re.fullmatch('[a-f0-9]{40}',sha)
    repo=entry.get('url','https://github.com/abap-documents/'+name)
    assert re.fullmatch('https://github.com/[a-zA-Z0-9-]+/[a-zA-Z0-9-]+',repo)
    dest=root/name
    dest.mkdir(parents=True,exist_ok=True)
    run('git','init','-q',cwd=dest)
    ref='refs/tags/'+entry['tag'] if 'tag' in entry else sha
    run('git','fetch','--quiet','--depth=1',repo,ref,cwd=dest)
    assert subprocess.check_output(['git','rev-parse','FETCH_HEAD^{commit}'],cwd=dest,text=True).strip()==sha,name
    run('git','checkout','--detach','-q',sha,cwd=dest)

def checkout(entries):
    with concurrent.futures.ThreadPoolExecutor(5) as pool:
        list(pool.map(fetch,entries.items()))

root=Path('.repos')
pins=read('releases.json')
checkout(pins)
def verify_downport(pair):
    name,item=pair
    if 'downport' not in item:return
    ref='refs/tags/'+item['tag']+'-702'
    run('git','fetch','--quiet','--depth=2','https://github.com/abap-documents/'+name,ref,cwd=root/name)
    commits=subprocess.check_output(['git','rev-list','--first-parent','-2','FETCH_HEAD'],cwd=root/name,text=True).splitlines()
    assert commits[0]==item['downport'] and item['sha'] in commits,name
with concurrent.futures.ThreadPoolExecutor(4) as pool:
    list(pool.map(verify_downport,pins.items()))
framework={}
for name in pins:
    if name.startswith('app-'):
        for lib,item in read(root/name/'.github/upstream.json').items():
            if lib in pins:continue
            if lib in framework:assert framework[lib]==item,lib
            framework[lib]=item
checkout(framework)
objects={}
combined=Path('combined')
if combined.exists():shutil.rmtree(combined)
for name in pins:
    if 'downport' not in pins[name]:continue
    src=root/name/'src'
    assert src.exists(),name
    for p in src.rglob('*.xml'):
        if p.name=='package.devc.xml':continue
        obj=p.name.lower()
        if obj.endswith(('.clas.xml','.intf.xml')):obj=obj.split('.')[0]
        if obj in objects:raise ValueError((obj,p,objects[obj]))
        objects[obj]=p
    shutil.copytree(src,combined/name)
print(len(objects),'distinct objects',flush=True)
biz=root/'abap-business-documents'
run('npm','ci',cwd=biz)
config=jsonc.loads((biz/'abaplint.jsonc').read_text())
config['global']['files']='/combined/**/*.*'
filters={'custom-controls':'/src/z2ui5_cl_cci*.clas.abap','ui-toolkit':'/src/00/**/*.*','abap2UI5':'/src/0[0-2]/**/*.*'}
# Only what decides whether the packages compile together: each repository applies the
# rules about style to its own source, with its own exceptions.
compiles=('parser_error','check_syntax','unknown_types','uncaught_exception','implement_methods',
    'method_implemented_twice','superclass_final','parser_missing_space')
config['rules']={rule:config['rules'].get(rule,True) for rule in compiles}
config['dependencies']=[{'url':v['url'],'folder':'/.repos/'+k,'files':filters.get(k,'/src/**/*.*')} for k,v in framework.items()]
Path('lint.json').write_text(json.dumps(config,indent=2))
run(biz/'node_modules/.bin/abaplint','lint.json')
run('python3','verify.py',cwd=root/'templates')
# Override only the disposable checkout to exercise the combined release set.
target=biz/'.github/upstream.json'
original=target.read_text()
try:
    target.write_text(json.dumps({name:pins[name]['sha'] for name in read(target)}))
    run('npm','test',cwd=biz)
finally:
    target.write_text(original)
run('node','scenario.mjs')
out=Path('results')
xml=ET.parse(out/'order.xml')
assert xml.findtext('.//{*}DuePayableAmount')=='293.81'
assert xml.findtext('.//{*}ExchangedDocument/{*}ID')=='DEMO-42'
with zipfile.ZipFile(out/'order.docx') as doc:
    assert doc.testzip() is None
    word=''.join(ET.fromstring(doc.read('word/document.xml')).itertext())
ET.parse(out/'order.svg')
pdf=subprocess.check_output(['pdftotext',out/'order.pdf','-'],text=True)
for document in (word,pdf,(out/'order.html').read_text()):
    assert 'DEMO-42' in document and 'Example AG' in document and '293.81' in document,document[:250]
assert 'DEMO-42' in (out/'order.zpl').read_text()
slip=subprocess.check_output(['pdftotext',out/'packing.pdf','-'],text=True)
bundle=subprocess.check_output(['pdftotext',out/'print-set.pdf','-'],text=True)
assert 'Packing slip' in slip and 'DEMO-42' in slip and '293.81' not in slip and '123.45' not in slip
pages=bundle.rstrip().split('\f')
assert len(pages)==2 and '293.81' in pages[0] and 'Packing slip' in pages[1]
comparison=[]
for old,new in zip(read('baseline.json'),read(out/'benchmark.json'),strict=True):
    assert old['count']==new['count']
    comparison.append(dict(lines=new['count'],baseline_ms=old['ms'],current_ms=new['ms'],
        bytes_delta={k:v-old['sizes'][k] for k,v in new['sizes'].items()}))
(out/'comparison.json').write_text(json.dumps(comparison,indent=2))
print('All format checks passed.')
