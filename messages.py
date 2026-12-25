"""Run published ABAP snippets against the pinned library in a disposable copy."""
from pathlib import Path as P
import json
import subprocess as sp
def load(path):
    return json.loads(P(path).read_text())

import shutil
t=P('.repos/check-messages')
t.mkdir(exist_ok=True)
for path in ['node_modules','deps']:
 if not (t/path).exists():(t/path).symlink_to((P('.repos/abap-business-documents')/path).resolve())
shutil.copytree('.repos/abap-textblocks/src',t/'node/downport',dirs_exist_ok=True)
# A release from before the shared tools package carries the transpiler setup in node/setup;
# later ones take it from the package in the borrowed node_modules.
config='node_modules/@abap-documents/tools/tools/lib/abap_transpile.json'
for name in ['abap-textblocks','abap-business-documents']:
 if (P('.repos')/name/'node/setup').exists():
  shutil.copytree(P('.repos')/name/'node/setup',t/'node/setup',dirs_exist_ok=True)
  config='node/setup/abap_transpile.json'
  break
p=next((t/'node/downport').glob('*testclasses.abap'))
decl=''
impl=''
for i,r in enumerate(load('.repos/templates/messages/catalog.json')):
 name=f'message_{i:02}'
 decl+='    METHODS '+name+' FOR TESTING.\n'
 impl+='  METHOD '+name+'.\n'+P('.repos/templates/messages/'+r['id']+'.abap').read_text()
 for line in r['preview'].splitlines()[1:]:
  impl+='    cl_abap_unit_assert=>assert_char_cp( act = body exp = `*'+line.replace('`','``')+'*` ).\n'
 impl+='  ENDMETHOD.\n'
p.write_text(p.read_text().replace('  PRIVATE SECTION.','  PRIVATE SECTION.\n'+decl,1).replace('CLASS ltcl_blocks IMPLEMENTATION.','CLASS ltcl_blocks IMPLEMENTATION.\n'+impl))

assert impl.count('  METHOD message_')==30
sp.run(['node_modules/.bin/abap_transpile',config],cwd=t,check=True)
result=sp.run(['node','node/output/index.mjs'],cwd=t,check=True,stdout=sp.PIPE,text=True)
print(result.stdout)
assert result.stdout.count('running ltcl_blocks->message_')==30
