"""Publish the releases the changelogs announce, with their 7.02 tags.

python3 publish.py                    list what would be published
python3 publish.py --publish          create the releases and tags (needs gh with write access)
python3 publish.py abap-output ...    only the repositories named

A repository is pending when the first version heading of its CHANGELOG.md on main is
newer than its tag in releases.json. The release points to main, the tag <version>-702
to the downport of exactly that commit. Afterwards run updates.py and review candidate.json.

A run can be repeated: a release or a 7.02 tag that exists is left alone, and what is missing
is added.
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

def changes(log,tag):
    """The newest version of a changelog and what changed since tag: a version between
    the two was never released, so its section belongs to this release."""
    found=re.findall(r'^## +(\d+\.\d+\.\d+) *\n(.*?)(?=^## |\Z)',log or '',re.S|re.M)
    if not found or number(found[0][0])<=number(tag):return None
    new=[(version,text.strip()) for version,text in found if number(version)>number(tag)]
    if len(new)==1:return new[0]
    return new[0][0],'\n\n'.join('## '+version+'\n\n'+text for version,text in new)

def pending(name,item):
    repo='repos/abap-documents/'+name
    log=gh('-H','Accept: application/vnd.github.raw+json',repo+'/contents/CHANGELOG.md',missing=True)
    # changes under a heading without a number would be left out without a word
    if re.search(r'^## +\[?Unreleased',log or '',re.I|re.M):
        print(name+': CHANGELOG.md has a section Unreleased - give it a version to publish it')
        return None
    found=changes(log,item['tag'])
    if not found:return None
    tag='v'+found[0]
    main=json.loads(gh(repo+'/commits/main'))['sha']
    # an earlier run may have published this version already, in whole or in part
    released=gh(repo+'/git/ref/tags/'+tag,missing=True) is not None
    if released:main=json.loads(gh(repo+'/commits/'+tag))['sha']
    notes=[found[1]]
    if name.startswith('app-'):notes.append(f'[Open the app](https://abap-documents.github.io/{name}/).')
    down=None
    if gh(repo+'/contents/src?ref='+main,missing=True):
        if gh(repo+'/git/ref/tags/'+tag+'-702',missing=True) is None:
            head=json.loads(gh(repo+'/commits/702'))
            if main not in (head['sha'],*(p['sha'] for p in head['parents'])):
                raise SystemExit(name+': branch 702 is not the downport of '+(tag+' any more - tag '+tag+'-702 by hand' if released else 'main yet - wait for auto_downport'))
            down=head['sha']
        notes.append(f'For Standard 7.02 use the matching {tag}-702 tag and compatible dependencies.')
    notes.append('Automated checks only. SAP installation, real deliveries and physical printer output are unverified.')
    if released and not down:return dict(name=name,tag=tag,done=True)
    return dict(repo=repo,name=name,tag=tag,main=main,down=down,released=released,body='\n\n'.join(notes))

if __name__=='__main__':
    pins=json.loads(Path('releases.json').read_text())
    named=[arg for arg in sys.argv[1:] if not arg.startswith('--')]
    unknown=[arg for arg in sys.argv[1:] if arg!='--publish' and arg not in pins]
    if unknown:raise SystemExit('Not in releases.json: '+', '.join(unknown))
    todo=[p for p in (pending(name,item) for name,item in pins.items() if not named or name in named) if p]
    for p in [p for p in todo if p.get('done')]:
        print(p['name'],p['tag'],'is published - run updates.py to move the manifest')
    todo=[p for p in todo if not p.get('done')]
    for p in todo:
        print(p['name'],pins[p['name']]['tag'],'→',p['tag'],p['main'][:7],'release exists,' if p['released'] else '','702 '+p['down'][:7] if p['down'] else 'no ABAP source')
        if '--publish' in sys.argv[1:]:
            if not p['released']:
                gh('-X','POST',p['repo']+'/releases','--input','-',data=json.dumps(dict(
                    tag_name=p['tag'],target_commitish=p['main'],name=p['name']+' '+p['tag'],body=p['body'])))
            if p['down']:
                gh('-X','POST',p['repo']+'/git/refs','--input','-',data=json.dumps(dict(ref='refs/tags/'+p['tag']+'-702',sha=p['down'])))
    print(len(todo),'published' if '--publish' in sys.argv[1:] else 'pending')
