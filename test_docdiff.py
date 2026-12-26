import json,os,tempfile,unittest,zipfile,subprocess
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
        path=self.root/name;path.write_text(data,encoding='utf-8');return path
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
    def archive(self,name,members):
        path=self.root/name
        with zipfile.ZipFile(path,'w') as z:
            for member,data in members.items():z.writestr(member,data)
        return path
    def test_word_separators(self):
        path=self.archive('a.docx',{'word/document.xml':'<d><p><pPr><tabs><tab/></tabs></pPr><r><t>Total</t><tab/><t>33.33</t></r><r><br/><t>To</t></r><r><t>day</t></r></p></d>'})
        self.assertEqual(extract(path),'Total 33.33 Today')
    def test_odt_headings_and_separators(self):
        path=self.archive('a.odt',{'content.xml':'<d><h>Invoice</h><p>Total<tab/>33<span>.33</span><line-break/>EUR<s/>net</p></d>'})
        self.assertEqual(extract(path),'Invoice\nTotal 33.33 EUR net')
    def test_word_text_box(self):
        box='<txbxContent><p><r><t>Box</t></r></p></txbxContent>'
        path=self.archive('a.docx',{'word/document.xml':'<d><p><r><t>RE</t><noBreakHyphen/><t>42</t></r><r><AlternateContent><Choice>'+box+'</Choice><Fallback>'+box+'</Fallback></AlternateContent></r></p></d>'})
        self.assertEqual(extract(path),'RE-42\nBox')
    def test_odt_note(self):
        path=self.archive('a.odt',{'content.xml':'<d><p>Total<note><note-body><p>Net</p></note-body></note> 33.33</p></d>'})
        self.assertEqual(extract(path),'Total 33.33\nNet')
    def test_text_behind_an_element(self):
        first,second=[self.write(name+'.svg','<svg><text>Total <tspan>net</tspan> '+amount+'</text></svg>') for name,amount in (('a','33.33'),('b','99.99'))]
        self.assertEqual(extract(first),'text Total\ntspan net\ntext 33.33')
        self.assertEqual(len(compare([first,second])),1)
    def test_more_than_two_decimals(self):
        profile={'price':{'pattern':r'Price\s+([0-9.]+)','decimal':'.'}}
        files=[self.write(str(i)+'.txt','Price '+v) for i,v in enumerate(['10.001','10.004','10.0010','33.3','33.300'])]
        self.assertEqual(len(compare(files[:2],profile)),1)
        self.assertEqual(compare([files[0],files[2]],profile),[])
        self.assertEqual(compare(files[3:],profile),[])
    def test_formula_results(self):
        sheet=lambda cell:self.archive('a.xlsx',{'xl/worksheets/sheet1.xml':'<d><row><c><v>1</v></c>'+cell+'</row></d>'})
        self.assertEqual(extract(sheet('<c t="str"><f>IF(A1=1,"","x")</f><v></v></c>')).strip(),'1')
        with self.assertRaisesRegex(ValueError,'Missing stored'):extract(sheet('<c><f>A1+1</f></c>'))
    def test_sheet_order(self):
        sheet=lambda text:'<d><row><c t="inlineStr"><is><t>'+text+'</t></is></c></row></d>'
        path=self.archive('a.xlsx',{f'xl/worksheets/sheet{n}.xml':sheet(str(n)) for n in (1,10,2)})
        self.assertEqual(extract(path),'1\n2\n10')
    def test_html_blocks(self):
        page=self.write('a.html','<h4>Order</h4><h5>RE-42</h5><div>Total</div>33.33<table><tr><td>A1</td></tr></table>EUR')
        self.assertEqual(extract(page).split(),['Order','RE-42','Total','33.33','A1','EUR'])
    def test_existing_folder(self):
        # 1 would say that the documents differ
        r=subprocess.run(['python3','docdiff.py',self.first,self.first,'--out',self.root],capture_output=True,text=True)
        self.assertEqual(r.returncode,2)
        self.assertIn('new output folder',r.stderr)
    def test_report_encoding(self):
        a=self.write('a.txt','Łódź 東京');b=self.write('b.txt','Kraków')
        env={**os.environ,'PYTHONUTF8':'0','PYTHONCOERCECLOCALE':'0','LC_ALL':'C'}
        r=subprocess.run(['python3','docdiff.py',a,b,'--out',self.root/'out'],env=env)
        self.assertEqual(r.returncode,1)
        self.assertIn('東京',(self.root/'out/report.html').read_text(encoding='utf-8'))
    def test_report(self):
        for n,b in enumerate([self.first,self.second,self.write('broken.xml','<')]):
            folder=self.root/str(n)
            r=subprocess.run(['python3','docdiff.py',self.first,b,'--out',folder])
            self.assertEqual(r.returncode,n)
            self.assertTrue((folder/'report.json').exists())
if __name__=='__main__':unittest.main()
