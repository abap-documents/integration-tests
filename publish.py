"""Publish the releases the changelogs announce, with their 7.02 tags.

python3 publish.py                    list what would be published
python3 publish.py --publish          create the releases and tags (needs gh with write access)
python3 publish.py abap-output ...    only the repositories named

A repository is pending when the first version heading of its CHANGELOG.md on main is
newer than its tag in releases.json. The release points to main, the tag <version>-702
to the downport of exactly that commit. Afterwards run updates.py and review candidate.json.
"""
from pathlib import Path
import json,re,subprocess,sys

def gh(*args,data=None,missing=False):
    done=subprocess.run(['gh','api',*args],capture_output=True,text=True,input=data)
    if done.returncode:
        if missing and 'HTTP 404' in done.stderr:return None
        raise SystemExit(done.stderr.strip())
    return done.stdout

def number(tag):
    return tuple(int(part) for part in tag.lstrip('v').split('.'))

def pending(name,item):
    repo='repos/abap-documents/'+name
    log=gh('-H','Accept: application/vnd.github.raw+json',repo+'/contents/CHANGELOG.md',missing=True)
    found=re.search(r'^## +(\d+\.\d+\.\d+) *\n(.*?)(?=^## |\Z)',log or '',re.S|re.M)
    if not found or number(found.group(1))<=number(item['tag']):return None
    tag='v'+found.group(1)
    main=json.loads(gh(repo+'/commits/main'))['sha']
    notes=[found.group(2).strip()]
    if name.startswith('app-'):notes.append(f'[Open the app](https://abap-documents.github.io/{name}/).')
    down=None
    if gh(repo+'/contents/src?ref='+main,missing=True):
        head=json.loads(gh(repo+'/commits/702'))
        if main not in (head['sha'],*(p['sha'] for p in head['parents'])):
            raise SystemExit(name+': branch 702 is not the downport of main yet - wait for auto_downport')
        down=head['sha']
        notes.append(f'For Standard 7.02 use the matching {tag}-702 tag and compatible dependencies.')
    notes.append('Automated checks only. SAP installation, real deliveries and physical printer output are unverified.')
    return dict(repo=repo,name=name,tag=tag,main=main,down=down,body='\n\n'.join(notes))

if __name__=='__main__':
    pins=json.loads(Path('releases.json').read_text())
    named=[arg for arg in sys.argv[1:] if not arg.startswith('--')]
    todo=[p for p in (pending(name,item) for name,item in pins.items() if not named or name in named) if p]
    for p in todo:
        print(p['name'],pins[p['name']]['tag'],'→',p['tag'],p['main'][:7],'702 '+p['down'][:7] if p['down'] else 'no ABAP source')
        if '--publish' in sys.argv[1:]:
            gh('-X','POST',p['repo']+'/releases','--input','-',data=json.dumps(dict(
                tag_name=p['tag'],target_commitish=p['main'],name=p['name']+' '+p['tag'],body=p['body'])))
            if p['down']:
                gh('-X','POST',p['repo']+'/git/refs','--input','-',data=json.dumps(dict(ref='refs/tags/'+p['tag']+'-702',sha=p['down'])))
    print(len(todo),'published' if '--publish' in sys.argv[1:] else 'pending')
