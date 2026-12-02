#!/usr/bin/env python3
"""Execute notebooks sequentially without starting a network kernel server."""
from pathlib import Path
import contextlib, io, json, os, sys, platform
import IPython.display
ROOT=Path(__file__).resolve().parents[1]; DL=ROOT/'doc/web/courses/exploring-qml/downloads'
os.chdir(DL);sys.path.insert(0,str(DL));original=IPython.display.display
try:
 for path in ([DL/sys.argv[1]] if len(sys.argv)>1 else sorted(DL.glob('0[123]_*.ipynb'))):
  nb=json.loads(path.read_text());ns={'__name__':'__main__'};count=0
  for cell in nb['cells']:
   if cell['cell_type']!='code':continue
   count+=1;outputs=[]
   def display(obj):
    data={'text/plain':str(obj)}
    if hasattr(obj,'_repr_svg_'):data['image/svg+xml']=obj._repr_svg_()
    outputs.append({'output_type':'display_data','data':data,'metadata':{}})
   IPython.display.display=display
   if 'display' in ns:ns['display']=display
   stream=io.StringIO()
   with contextlib.redirect_stdout(stream),contextlib.redirect_stderr(stream):exec(compile(cell['source'],f'{path.name}:cell{count}','exec'),ns)
   if stream.getvalue():outputs.append({'output_type':'stream','name':'stdout','text':stream.getvalue()})
   cell['execution_count']=count;cell['outputs']=outputs
  nb['metadata']['language_info']['version']=platform.python_version()
  path.write_text(json.dumps(nb,indent=1));print(path.name,count,'executed cells',flush=True)
finally:IPython.display.display=original
