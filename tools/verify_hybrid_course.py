#!/usr/bin/env python3
"""Verify generated links, notebook outputs, provenance and numerical references."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import hashlib, json, zipfile

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'doc/web/courses/quantum-hybrid'
DL=OUT/'downloads'

class Page(HTMLParser):
    def __init__(self,text):
        super().__init__(); self.links=[]; self.ids=set(); self.duplicates=[]
        self.feed(text)
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        for key in ['href','src']:
            if key in attrs: self.links.append(attrs[key])
        if 'id' in attrs:
            if attrs['id'] in self.ids: self.duplicates.append(attrs['id'])
            self.ids.add(attrs['id'])

pages=[*OUT.glob('*.html'),ROOT/'doc/web/index.html']
count=0
for path in pages:
    page=Page(path.read_text())
    assert not page.duplicates,(path,page.duplicates)
    for link in page.links:
        parsed=urlsplit(link)
        if parsed.scheme or parsed.netloc: continue
        target=(path.parent/unquote(parsed.path)).resolve() if parsed.path else path
        assert target.exists(),(path,link,'missing')
        if parsed.fragment and target.suffix=='.html':
            assert unquote(parsed.fragment) in Page(target.read_text()).ids,(path,link,'missing fragment')
        count+=1
home=(ROOT/'doc/web/index.html').read_text()
assert 'href="courses/quantum-hybrid/index.html"' in home
assert 'Legal name: QTAI AS' in home and 'Organization number: 938 918 422' in home
assert 'courses/quantum-introduction/index.html' in home and 'courses/exploring-qml/index.html' in home

notebooks=sorted(DL.glob('0[1-5]_*.ipynb'))
assert len(notebooks)==5
cells,images=0,0
for path in notebooks:
    notebook=json.loads(path.read_text())
    for cell in notebook['cells']:
        source=cell['source'] if isinstance(cell['source'],str) else ''.join(cell['source'])
        assert not any(ord(ch)<32 and ch not in '\n\t' for ch in source),(path,'control character')
        if cell['cell_type']=='markdown':
            assert '\t' not in source,(path,'unexpected tab in Markdown math')
        if cell['cell_type']=='code':
            compile(source,str(path),'exec')
            assert cell['execution_count'] is not None,(path,'unexecuted cell')
            assert not any(o['output_type']=='error' for o in cell['outputs']),(path,'cell error')
            cells+=1
            images+=sum('image/png' in o.get('data',{}) for o in cell['outputs'])
assert images>=4,('missing executed plot outputs',images)

r=json.loads((DL/'results/results.json').read_text())
assert abs(r['h2']['exact_total']-r['h2']['vqe_total'])<1e-8
assert 0<r['pairing']['ansatz_gap']<.01
assert abs(r['maxcut']['runs'][0]['expected_cut']-3)<1e-7
assert r['frameworks']['ordering_check']=='passed'
for result in r['portfolio']['runs']:
    assert sum(result['counts'])==4096
    assert abs(sum(result['probabilities'])-1)<1e-10

manifest=json.loads((DL/'source-manifest.json').read_text())
for record in manifest['files']:
    source=Path(record['path'])
    if source.exists():
        assert hashlib.sha256(source.read_bytes()).hexdigest()==record['sha256'],('source changed',source)
price_source=next(v for v in manifest['files'] if v['path'].endswith('sp500_weekly.csv'))
assert hashlib.sha256((DL/'data/archival_prices.csv').read_bytes()).hexdigest()==price_source['sha256']
for filename in ['QTAI_hybrid_workbook.pdf','QTAI_hybrid_slides.pdf']:
    assert (DL/filename).read_bytes().startswith(b'%PDF')

with zipfile.ZipFile(DL/'QTAI_hybrid_teaching_package.zip') as archive:
    assert archive.testzip() is None
    assert all(not name.startswith('/') and '..' not in Path(name).parts and '__pycache__' not in name for name in archive.namelist())
    for filename in ['README.md','frameworks.qs','hybrid_core.py','data/h2_sto3g.json',*map(lambda p:p.name,notebooks)]:
        assert filename in archive.namelist()
        assert archive.read(filename)==(DL/filename).read_bytes(),('stale archive',filename)
print(f'Passed: {len(pages)} HTML pages, {count} local links, 5 executed notebooks / {cells} code cells / {images} plots, numeric references, source hashes and ZIP contents.')
