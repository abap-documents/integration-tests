"""Bundle ABAP sources and public contracts from verified release checkouts."""
from pathlib import Path
import json, zipfile, subprocess

def build():
    pins=json.loads(Path('releases.json').read_text())
    target=Path('results/ABAP-Documents-SDK.zip')
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as out:
        for path in ('PLATFORM.md','releases.json','api.json','README.md','compare.py','docdiff.py','fields.json'):
            out.write(path)
        for repo,ref in pins.items():
            if 'downport' not in ref:
                continue
            root=Path('.repos')/repo
            commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()
            if commit!=ref['sha']:
                raise ValueError('Wrong checkout for '+repo)
            files=subprocess.check_output(['git','ls-tree','-r','--name-only',commit,'--','src','.abapgit.xml','LICENSE','README.md','CHANGELOG.md'],cwd=root,text=True).splitlines()
            for item in files:
                out.write(root/item,repo+'/'+item)
    with zipfile.ZipFile(target) as src:
        assert src.testzip() is None
        for repo,ref in pins.items():
            if 'downport' in ref:
                assert any(f.startswith(repo+'/src/') for f in src.namelist()),repo

if __name__=='__main__':
    build()
