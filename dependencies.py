"""Report package-local pins against the release train without changing source."""
from pathlib import Path
import difflib, json, re

def changes(pins, checkout):
    result={}
    for repo in pins:
        for path in ('.github/upstream.json','.github/702.json'):
            file=checkout/repo/path
            if not file.exists():
                continue
            original=file.read_text()
            metadata=json.loads(original)
            replacements={}
            for key,ref in metadata.items():
                target=key.removesuffix('-702')
                if target not in pins:
                    continue
                actual=ref['commit'] if isinstance(ref,dict) else ref
                desired=pins[target]['downport' if path.endswith('/702.json') else 'sha']
                if actual==desired:
                    continue
                for revision in (actual,desired):
                    if not re.fullmatch('[a-f0-9]{40}',revision):
                        raise ValueError((repo,key))
                if original.count(actual)!=1:
                    raise ValueError(f'Review shared reference {repo} {key} manually')
                replacements[actual]=desired
            revised=original
            for old,new in replacements.items():
                revised=revised.replace(old,new)
            if original!=revised:
                result.setdefault(repo,[]).extend(difflib.unified_diff(
                    original.splitlines(True),revised.splitlines(True),'a/'+path,'b/'+path))
    return result

if __name__=='__main__':
    pins=json.loads(Path('releases.json').read_text())
    patches=changes(pins,Path('.repos'))
    dest=Path('results')
    dest.mkdir(exist_ok=True)
    for repo,patch in patches.items():
        (dest/(repo+'.patch')).write_text(''.join(patch))
    (dest/'dependencies.json').write_text(json.dumps({'repositories':len(pins),'updates':sorted(patches)},indent=2))
    print('Dependency patch proposals:',sorted(patches))
