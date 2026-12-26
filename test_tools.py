"""Tests of the scripts that need neither the libraries nor the network."""
import json,subprocess,unittest
from pathlib import Path
import jsonc
from compare import part
from matrix import HEAD,render
from publish import changes

class TestTools(unittest.TestCase):
    def test_configuration_with_comments(self):
        text='''{
  // "a": 1,
  "url": "https://example.com/**/*.*", /* , ] */
  "quote": "\\"// no comment, ]",
  "list": [1, 2, /* the last */ ],
}'''
        self.assertEqual(jsonc.loads(text),{'url':'https://example.com/**/*.*','quote':'"// no comment, ]','list':[1,2]})
    def test_plain_json(self):
        self.assertEqual(jsonc.loads(Path('releases.json').read_text()),json.loads(Path('releases.json').read_text()))
    def test_name_with_a_point(self):
        self.assertEqual(part(Path('out/RE-1.2'),'.xml'),Path('out/RE-1.2.xml'))
        self.assertEqual(part(Path('out/order'),'.diff.json'),Path('out/order.diff.json'))
    def test_matrix_keeps_the_notes(self):
        text='\n'.join(['Before','',HEAD,'| --- | --- | --- | --- |','| a | old | old | By hand |','','After'])
        lines=render(text,{'b':{'tag':'v1.0.0'},'a':{'tag':'v2.0.0','downport':'x'}}).split('\n')
        self.assertEqual((lines[0],lines[-1]),('Before','After'))
        self.assertTrue(lines[4].startswith('| a | [v2.0.0]') and lines[4].endswith('| By hand |') and 'v2.0.0-702' in lines[4])
        self.assertTrue(lines[5].endswith('| — | Not assessed |'))
    def test_the_notes_of_a_release_hold_every_version_since_the_last_one(self):
        log='# Changes\n\n## 0.11.1\n\nFix a font.\n\n## 0.11.0\n\nMigration: rename a call.\n\n## 0.10.0\n\nOld.\n\n## API policy\n\nText.\n'
        self.assertEqual(changes(log,'v0.10.0'),('0.11.1','## 0.11.1\n\nFix a font.\n\n## 0.11.0\n\nMigration: rename a call.'))
        self.assertEqual(changes(log,'v0.11.0'),('0.11.1','Fix a font.'))
        self.assertIsNone(changes(log,'v0.11.1'))
        self.assertIsNone(changes('# Changes\n','v0.1.0'))

    def test_publish_refuses_an_unknown_name(self):
        done=subprocess.run(['python3','publish.py','abap-pfd','--publish'],capture_output=True,text=True)
        self.assertEqual(done.returncode,1)
        self.assertIn('Not in releases.json: abap-pfd',done.stderr)
if __name__=='__main__':unittest.main()
