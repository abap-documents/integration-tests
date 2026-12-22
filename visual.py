"""Render only synthetic fixtures included in the reviewed release set."""
from pathlib import Path
from subprocess import run,check_output
from PIL import Image,ImageChops,ImageStat
import json

out=Path('results')
templates=Path('.repos/templates')
word=out/'word'
word.mkdir(exist_ok=True)
run(['libreoffice','--headless','--convert-to','pdf','--outdir',word,out/'order.docx'],check=True,timeout=60)
assert 'DEMO-42' in check_output(['pdftotext',word/'order.pdf','-'],text=True)

def preview(pdf,prefix):
    run(['pdftoppm','-singlefile','-scale-to','1024','-png',pdf,prefix],check=True)
    im=Image.open(prefix.with_suffix('.png')).convert('RGB')
    assert ImageStat.Stat(im.convert('L')).stddev[0]>2,pdf
    return im

for pdf in [out/'order.pdf',word/'order.pdf']:
    preview(pdf,pdf.with_suffix(''))
distances={}
for pdf in (templates/'reports').glob('*.pdf'):
    sample=preview(pdf,out/pdf.stem)
    ref=Image.open(pdf.with_suffix('.png')).convert('RGB')
    delta=ImageChops.difference(sample.resize((160,220)),ref.resize((160,220)))
    distance=sum(ImageStat.Stat(delta).mean)/3
    distances[pdf.name]=distance
    assert distance<32,(pdf,distance)
assert len(distances)>=3
(out/'visual.json').write_text(json.dumps(distances,indent=2))
for dpi in [203,300,600]:
    name='sscc-'+str(dpi)
    path=out/(name+'.png')
    run(['rsvg-convert','-w',str({203:800,300:1200,600:2400}[dpi]),'-o',path,templates/'shipping'/(name+'.svg')],check=True)
    code=check_output(['zbarimg','--quiet','--raw',path])
    assert b'00340123450000000024' in code,(name,code)
    print(name,'SSCC verified')

# Compare every supplied pack with the checked-in rendering made by a second rasterizer.
packs=json.loads((templates/'packs/index.json').read_text())
for item in packs:
    folder=templates/item['dir']
    image=preview(folder/'output.pdf',out/item['id'])
    reference=Image.open(folder/'preview.png').convert('RGB')
    diff=ImageChops.difference(image.resize(reference.size),reference)
    diff.save(out/(item['id']+'-diff.png'))
    distance=sum(ImageStat.Stat(diff).mean)/3
    assert distance<12,(item['id'],distance)
    distances[item['id']]=distance
(out/'visual.json').write_text(json.dumps(distances,indent=2))
