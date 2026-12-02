#!/usr/bin/env python3
"""Check internal links, result consistency, saved notebooks and lab arithmetic."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json, math, statistics, subprocess, shutil, zipfile
ROOT=Path(__file__).resolve().parents[1];COURSE=ROOT/'doc/web/courses/exploring-qml';DL=COURSE/'downloads'
class Page(HTMLParser):
 def __init__(self,path):
  super().__init__();self.links=[];self.ids=set();self.labels=[];self.feed(path.read_text())
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id' in a:self.ids.add(a['id'])
  if tag=='label' and 'for' in a:self.labels.append(a['for'])
  for key in ['href','src']:
   if key in a:self.links.append(a[key])
pages=[ROOT/'doc/web/index.html']+sorted(COURSE.glob('*.html'));cache={};count=0
for path in pages:
 page=cache.setdefault(path,Page(path))
 for label in page.labels:assert label in page.ids,(path,label)
 for href in page.links:
  u=urlsplit(href)
  if u.scheme or u.netloc:continue
  target=(path.parent/unquote(u.path)).resolve() if u.path else path
  if target.is_dir():target=target/'index.html'
  assert target.exists(),(path,href)
  if u.fragment and target.suffix=='.html':
   p=cache.setdefault(target,Page(target));assert unquote(u.fragment) in p.ids,(path,href)
  count+=1
print('Validated',len(pages),'HTML pages and',count,'local links/assets/fragments.')
homepage=(ROOT/'doc/web/index.html').read_text()
assert 'href="courses/quantum-introduction/index.html"' in homepage
assert 'href="courses/exploring-qml/index.html"' in homepage
nbcounts=[]
for path in sorted(DL.glob('0[123]_*.ipynb')):
 nb=json.loads(path.read_text());cells=[c for c in nb['cells'] if c['cell_type']=='code']
 assert all(c['execution_count'] for c in cells),path
 assert not any(o['output_type']=='error' for c in cells for o in c['outputs']),path
 nbcounts.append(len(cells))
assert len(nbcounts)==3
print('Saved notebooks:',nbcounts,'executed cells; no error outputs.')
r=json.loads((DL/'results.json').read_text());assert r['cnn']['test_n']==10000 and r['matched']['test_n']==1000
def check_run(run,n):
 cm=run['confusion_matrix'];assert sum(map(sum,cm))==n
 assert math.isclose(sum(cm[i][i] for i in range(len(cm)))/n,run['test_accuracy'])
 assert len(run['predictions'])==n
 if 'history' in run:
  best=min(run['history'],key=lambda x:x['val_loss']);assert best['epoch']==run['best_epoch']
for run in r['cnn']['runs']:check_run(run,10000)
for m in r['matched']['models']:
 if 'runs' in m:
  for run in m['runs']:check_run(run,1000)
  assert math.isclose(statistics.mean(x['test_accuracy'] for x in m['runs']),m['test_accuracy'])
  assert math.isclose(statistics.stdev(x['test_accuracy'] for x in m['runs']),m['test_seed_sd'])
 else:
  check_run(m,1000);assert len(m['trials'])==9
  assert max(t['val_accuracy'] for t in m['trials'])==m['val_accuracy']
print('Accuracy, selection, confusion matrices and seed summaries agree.')
if shutil.which('node'):
 script="""const assert=require('assert');const m=require(process.argv[1]);
assert(Math.abs(m.overlap(0,90,1)-.5)<1e-12);assert(m.overlap(0,180,2)===1);
assert(m.cost('kernel',600,12,32,1024)===184012800);
assert(m.cost('gradient',600,12,32,1024)===786432);
assert(m.cost('patches',100,12,32,512)===10035200);
const r=m.readout(.6,.1,10000);assert(Math.abs(r.mean-.48)<1e-12);assert(Math.abs(r.bias+.12)<1e-12);
assert(Math.abs(m.readout(0,0,10000).se-.01)<1e-12);
console.log('Interactive lab numerical checks passed.');"""
 subprocess.run(['node','-e',script,str(COURSE/'lab.js')],check=True)
else:print('Node unavailable: browser-model arithmetic checks skipped.')
for name in ['QTAI_QML_workbook.pdf','QTAI_QML_slides.pdf']:assert (DL/name).read_bytes().startswith(b'%PDF-')
with zipfile.ZipFile(DL/'QTAI_QML_teaching_package.zip') as z:
 assert z.testzip() is None
 for name in ['01_classical_mnist.ipynb','02_quantum_kernels.ipynb','03_variational_qml.ipynb','qml_experiments.py','mnist_3_8.npz','results.json']:assert name in z.namelist()
print('PDF headers and teaching archive checked.')
