import json,tempfile,unittest,zipfile,subprocess
from pathlib import Path
from docdiff import compare,extract

class TestDocuments(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.profile=json.loads(Path('fields.json').read_text())
        self.first=self.write('first.txt','Invoice #RE-42\nPosition A1\nPosition A2\nTotal 33,33 EUR')
        self.second=self.write('other.xml','<d><InvoiceID>RE-42</InvoiceID><Product>A1</Product><Product>A2</Product><AmountDue>33.33</AmountDue></d>')
    def write(self,name,data):
        path=self.root/name;path.write_text(data);return path
    def test_equivalent(self):
        h=self.write('a.html','<script>Total 20.00</script><p>Invoice RE-42</p><p>Item A1</p><p>Item A2</p><p>Total 33.33</p>')
        self.assertEqual(compare([self.first,self.second,h],self.profile),[])
    def test_changes(self):
        self.second.write_text(self.second.read_text().replace('A1','B1').replace('33.33','33.34'))
        self.assertEqual([x['field'] for x in compare([self.first,self.second],self.profile)],['amount','item'])
        self.assertTrue(compare([self.first,self.second]))
    def test_missing_and_empty(self):
        p=self.write('a.txt','unrelated')
        self.assertEqual(len(compare([p,p],self.profile)),3)
        p.write_text('')
        with self.assertRaises(ValueError):compare([p,p])
    def test_html_head(self):
        text=self.write('a.txt','Invoice RE-42')
        for page in ['<!doctype html><html><head><meta charset="utf-8"><title>Order</title><body><p>Invoice RE-42</p></body></html>',
                     '<!doctype html><head><title>Order</title><p>Invoice RE-42</p>',
                     '<!doctype html><title>Order</title><p>Invoice RE-42</p>',
                     '<html><head><style>p{color:red}</style></head><body><p>Invoice RE-42</p></body></html>']:
            self.assertEqual(compare([text,self.write('a.html',page)]),[],page)
    def test_decimal_separator(self):
        p=self.write('a.txt','Total 33,33')
        profile={'amount':{'pattern':r'Total\s+([0-9.,]+)','decimal':'.'}}
        with self.assertRaisesRegex(ValueError,'Ambiguous number 33,33'):compare([p,p],profile)
        profile['amount']['decimal']=','
        self.assertEqual(compare([p,p],profile),[])
    def test_containers(self):
        for suffix,member,data in [('docx','word/document.xml','<d><p><t>Hello</t></p></d>'),('odt','content.xml','<d><p>Hello</p></d>'),('xlsx','xl/worksheets/sheet1.xml','<d><row><c t="inlineStr"><is><t>Hello</t></is></c></row></d>')]:
            path=self.root/('a.'+suffix)
            with zipfile.ZipFile(path,'w') as z:z.writestr(member,data)
            self.assertEqual(extract(path),'Hello')
    def test_report(self):
        for n,b in enumerate([self.first,self.second,self.write('broken.xml','<')]):
            folder=self.root/str(n)
            r=subprocess.run(['python3','docdiff.py',self.first,b,'--out',folder])
            self.assertEqual(r.returncode,n)
            self.assertTrue((folder/'report.json').exists())
if __name__=='__main__':unittest.main()
