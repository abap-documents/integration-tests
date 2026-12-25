"""Build individual ABAP package ZIPs directly from the verified Git objects."""
import hashlib,io,json,subprocess,zipfile
from pathlib import Path
pins=json.loads(Path('releases.json').read_text())
root=Path('.repos')
index=[]
with zipfile.ZipFile('results/Offline-Sources.zip','w') as bundle:
    for name,pin in pins.items():
        if 'downport' not in pin:
            continue
        for key,suffix in [('sha',''),('downport','-702')]:
            sha=pin[key]
            tag=pin['tag']+suffix
            path=f'{name}/{name}-{tag}.zip'
            data=subprocess.check_output(['git','archive','--format=zip',sha,'--','src','.abapgit.xml','LICENSE*','README*'],cwd=root/name)
            with zipfile.ZipFile(io.BytesIO(data)) as package:
                assert package.testzip() is None
                assert any(f.endswith('.abap') for f in package.namelist()),path
                metadata='.abapgit.xml' in package.namelist()
            bundle.writestr(path,data)
            index.append(dict(path=path,commit=sha,tag=tag,sha256=hashlib.sha256(data).hexdigest(),abapgit_metadata=metadata))
    bundle.writestr('packages.json',json.dumps(index,indent=2))
    bundle.write('PLATFORM.md')
    bundle.write('releases.json')
    bundle.writestr('README.txt','Extract the outer ZIP first. Choose one source family. Install individual repositories in dependency order. External frameworks and browser builds are separate. Check package metadata and activation in your environment. No SAP activation was performed.')
print(len(index),'source packages verified')
