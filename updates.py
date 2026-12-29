"""Generate a candidate manifest for review without executing newer code."""
from pathlib import Path
import json,re,subprocess,time
pins=json.loads(Path('releases.json').read_text())
def number(tag):
    return tuple(int(part) for part in tag[1:].split('.'))
for name,item in pins.items():
    def api(path,missing=False):
        for wait in (2,10,30,0):
            done=subprocess.run(['gh','api','repos/abap-documents/'+name+'/'+path],capture_output=True,text=True)
            if not done.returncode:return json.loads(done.stdout)
            if 'HTTP 404' in done.stderr:break
            time.sleep(wait)
        if missing and 'HTTP 404' in done.stderr:return None
        # one failed request of about a hundred ended the weekly run, without its reason
        raise SystemExit(name+'/'+path+': '+done.stderr.strip())
    tag=api('releases/latest')['tag_name']
    assert re.fullmatch(r'v\d+\.\d+\.\d+',tag)
    if number(tag)<number(item['tag']):
        # tagged, release not published yet: the manifest is ahead and stays
        print(name,item['tag'],'is newer than the latest release',tag)
        continue
    sha=api('commits/'+tag)['sha']
    # an entry has a downport as long as its release has ABAP source
    if api('contents/src?ref='+tag,missing=True):
        down=api('commits/'+tag+'-702')
        assert down['sha']==sha or down['parents'][0]['sha']==sha,name
        if item['tag']==tag and 'downport' in item:
            assert item['downport']==down['sha'], 'Downport tag changed for '+name
        item['downport']=down['sha']
    else:
        item.pop('downport',None)
    if item['tag']==tag:
        assert item['sha']==sha, 'Tag changed for '+name
    else:
        print(name,item['tag'],'→',tag)
        item.update(tag=tag,sha=sha)
Path('candidate.json').write_text(json.dumps(pins,indent=2)+'\n')
