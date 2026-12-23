"""Conservative public declaration snapshots for pinned ABAP sources."""
from pathlib import Path
import re, json,sys,difflib

def contract(path):
    text=path.read_text(encoding='utf-8-sig')
    body='\n'.join(line.split('"',1)[0] for line in text.splitlines() if not line.startswith('*'))
    if path.name.endswith('.clas.abap'):
        start=re.search(r'\bPUBLIC\s+SECTION\s*\.',body,re.I)
        if not start:return ''
        body=re.split(r'\b(?:(?:PRIVATE|PROTECTED)\s+SECTION|ENDCLASS)\s*\.',body[start.end():],maxsplit=1,flags=re.I)[0]
    return re.sub(r'\s+',' ',body).strip().replace('. ','.\n')

def snapshot():
    data={}
    for repo in json.loads(Path('releases.json').read_text()):
        src=Path('.repos')/repo/'src'
        for f in sorted(src.rglob('*.abap')):
            if f.name.endswith(('.clas.abap','.intf.abap')):
                data[repo+'/'+f.name]=contract(f)
    return data

if __name__=='__main__':
    source=Path('api.json')
    current=snapshot()
    if sys.argv[1:]==['--record']:
        source.write_text(json.dumps(current,indent=2,sort_keys=True,ensure_ascii=False)+'\n')
    else:
        expected=json.loads(source.read_text())
        changes=[]
        for key in sorted(set(current)|set(expected)):
            if current.get(key)!=expected.get(key):
                changes.extend(difflib.unified_diff(expected.get(key,'').splitlines(),current.get(key,'').splitlines(),key,key,lineterm=''))
        if changes:
            risks={}
            for key in set(current)|set(expected):
                before=set(expected.get(key,'').splitlines())
                after=set(current.get(key,'').splitlines())
                if before!=after:
                    risks[key]='review removal or signature change' if before-after else 'additive'
            Path('api-risk.json').write_text(json.dumps(risks,indent=2,sort_keys=True))
            print(risks)
            Path('api.diff').write_text('\n'.join(changes))
            print('\n'.join(changes[:70]))
            raise SystemExit('Review API changes, document migration and refresh api.json intentionally')
        print(len(current),'declaration snapshots match')
