#!/usr/bin/env python3
"""Check course links, fragments, downloads, source structure and notebook outputs."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import json
import subprocess
import zipfile

ROOT=Path(__file__).resolve().parents[1]
WEB=ROOT/'doc/web'
COURSE=WEB/'courses/quantum-introduction'

class Page(HTMLParser):
    def __init__(self,path):
        super().__init__();self.path=path;self.ids=[];self.links=[];self.h1=0
        self.feed(path.read_text(encoding='utf-8'))
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        if tag=='h1':self.h1+=1
        for key in ['href','src']:
            if key in a:self.links.append(a[key])

pages={p.resolve():Page(p) for p in [WEB/'index.html',WEB/'privacy.html',*COURSE.glob('*.html')]}
errors=[];links=0
for path,page in pages.items():
    if len(page.ids)!=len(set(page.ids)):errors.append(f'Duplicate ids in {path}')
    if path.parent==COURSE and page.h1!=1:errors.append(f'Expected one h1 in {path}')
    for link in page.links:
        parts=urlsplit(link)
        if parts.scheme or parts.netloc:continue
        if parts.path.startswith('/'):
            errors.append(f'Root-relative link breaks GitHub Pages base: {path}: {link}');continue
        target=(path.parent/unquote(parts.path)).resolve() if parts.path else path
        if target.is_dir():target=target/'index.html'
        links+=1
        if not target.exists():errors.append(f'Missing target: {path}: {link}');continue
        if parts.fragment and target.suffix=='.html':
            target_page=pages.get(target) or Page(target)
            if unquote(parts.fragment) not in target_page.ids:errors.append(f'Missing fragment: {path}: {link}')

nb=json.loads((COURSE/'downloads/QTAI_quantum_experiments.ipynb').read_text())
code=[c for c in nb['cells'] if c['cell_type']=='code']
assert len(code)==7
assert all(c['execution_count'] is not None for c in code), 'Notebook is not executed'
assert not any(o['output_type']=='error' for c in code for o in c['outputs'])
assert sum(o['output_type']=='display_data' for c in code for o in c['outputs'])==4

js=r'''
const assert=require('node:assert/strict');
const m=require('./doc/web/courses/quantum-introduction/lab.js');
const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-9,`${a} != ${b}`);
near(m.interference(0,1),0);near(m.interference(180,1),1);
near(m.interference(90,1),0.5);near(m.interference(0,0),0.5);
for(let p=0;p<=360;p++)for(const v of [0,0.5,1])assert.ok(m.interference(p,v)>=0&&m.interference(p,v)<=1);
assert.deepEqual(m.bell('bell','z'),m.bell('mixture','z'));
assert.deepEqual(m.bell('bell','x'),[0.5,0,0,0.5]);
assert.deepEqual(m.bell('mixture','x'),[0.25,0.25,0.25,0.25]);
near(m.energy(m.minimiser),m.ground);
for(let t=0;t<=360;t++)assert.ok(m.energy(t)>=m.ground-1e-10);
near(m.sensing(0.5,'total').relative,1);near(m.sensing(1,'repetitions').relative,1);
near(m.sensing(Math.log(Math.sqrt(2)),'total').bellRatio,1);
assert.equal(m.sample(0,10,()=>0.5),0);assert.equal(m.sample(1,10,()=>0.5),10);
console.log('Numerical lab checks passed.');
'''
subprocess.run(['node','-e',js],cwd=ROOT,check=True)
if errors:raise SystemExit('\n'.join(errors))
print(f'Validated {len(pages)} HTML pages and {links} local links/assets/fragments.')
print('Notebook: 7 executed cells, 4 inline charts, no error outputs.')
print('PDF header checks:',end=' ')
for path in (COURSE/'downloads').glob('*.pdf'):
    assert path.read_bytes().startswith(b'%PDF-'),path
    print(path.name,end=' ')
print()
archive=COURSE/'downloads/QTAI_quantum_course.zip'
if archive.exists():
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert {'QTAI_quantum_slides.pdf','QTAI_quantum_workbook.pdf','QTAI_quantum_experiments.ipynb'}<=set(z.namelist())
    print('Teaching ZIP integrity checked.')
