"""Offline scan checks on synthetic inputs only."""
from pathlib import Path
import runpy, subprocess, tempfile
tool=Path('.repos/app-einvoice-viewer/web/tools/ocr.py')
ocr=runpy.run_path(str(tool))
assert list(ocr['rows']('1 Pump x 2 246.90 EUR'))==['1;2;246.90']
assert not list(ocr['rows']('missing amount'))
with tempfile.TemporaryDirectory() as temp:
    path=Path(temp)/'bad.pdf'
    path.write_bytes(b'%PDF-broken')
    try:
        ocr['extract'](path)
    except subprocess.CalledProcessError:
        pass
    else:
        raise AssertionError('Malformed file accepted')
    with path.open('wb') as stream:
        stream.truncate(10000001)
    try:
        ocr['extract'](path)
    except ValueError as exc:
        assert '10 MB' in str(exc)
    else:
        raise AssertionError('Size limit missing')
with open('results/ocr-candidates.txt','w') as stream:
    subprocess.run(['python3',tool,'results/order.pdf'],stdout=stream,check=True)
