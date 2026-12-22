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
    if item['tag']==tag:
        assert item['sha']==sha, 'Tag changed for '+name
    else:
        print(name,item['tag'],'→',tag)
        item.update(tag=tag,sha=sha)
Path('candidate.json').write_text(json.dumps(pins,indent=2)+'\n')
