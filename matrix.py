"""Write the release table of PLATFORM.md from releases.json: python3 matrix.py [--check]."""
from pathlib import Path
import json,re,sys

HEAD='| Component | Source | Standard 7.02 | Before 1.0 |'
URL='https://github.com/abap-documents/'

def table(pins,notes):
    rows=[HEAD,'| --- | --- | --- | --- |']
    for name in sorted(pins):
        tag=pins[name]['tag']
        down=f'[{tag}-702]({URL}{name}/tree/{tag}-702)' if 'downport' in pins[name] else '—'
        rows.append(f'| {name} | [{tag}]({URL}{name}/tree/{tag}) | {down} | {notes.get(name,"Not assessed")} |')
    return rows

def render(text,pins):
    lines=text.split('\n')
    start=lines.index(HEAD)
    end=next(i for i in range(start,len(lines)) if not lines[i].startswith('|'))
    # the last column is written by hand and stays with its component
    notes={}
    for line in lines[start+2:end]:
        cells=[c.strip() for c in line.strip('|').split('|')]
        notes[cells[0]]=cells[-1]
    return '\n'.join(lines[:start]+table(pins,notes)+lines[end:])

if __name__=='__main__':
    path=Path('PLATFORM.md')
    current=path.read_text(encoding='utf-8')
    wanted=render(current,json.loads(Path('releases.json').read_text()))
    if sys.argv[1:]==['--check']:
        if current!=wanted:
            raise SystemExit('PLATFORM.md does not show releases.json - run python3 matrix.py')
        print('PLATFORM.md shows releases.json')
    else:
        path.write_text(wanted,encoding='utf-8')
