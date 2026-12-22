"""Generate a candidate manifest for review without executing newer code."""
from pathlib import Path
import json,re,subprocess
pins=json.loads(Path('releases.json').read_text())
for name,item in pins.items():
    def api(path):
        return json.loads(subprocess.check_output(['gh','api','repos/abap-documents/'+name+'/'+path]))
    tag=api('releases/latest')['tag_name']
    assert re.fullmatch(r'v\d+\.\d+\.\d+',tag)
    sha=api('commits/'+tag)['sha']
    if name=='samples' or name.startswith(('app-', 'abap-')):
        down=api('commits/'+tag+'-702')
        assert down['sha']==sha or down['parents'][0]['sha']==sha,name
        if item['tag']==tag and 'downport' in item:
            assert item['downport']==down['sha'], 'Downport tag changed for '+name
        item['downport']=down['sha']
    if item['tag']==tag:
        assert item['sha']==sha, 'Tag changed for '+name
    else:
        print(name,item['tag'],'→',tag)
        item.update(tag=tag,sha=sha)
Path('candidate.json').write_text(json.dumps(pins,indent=2)+'\n')
