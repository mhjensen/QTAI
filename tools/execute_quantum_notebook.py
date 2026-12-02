#!/usr/bin/env python3
"""Execute every notebook code cell sequentially and save real outputs.

Uses a shared Python namespace rather than a kernel subprocess, so no network
ports are needed. Requires NumPy, nbformat, and IPython in the chosen Python.
"""
from pathlib import Path
from contextlib import redirect_stdout, redirect_stderr
import io
import nbformat
import IPython.display

path=Path(__file__).resolve().parents[1]/'doc/web/courses/quantum-introduction/downloads/QTAI_quantum_experiments.ipynb'
nb=nbformat.read(path,as_version=4)
namespace={'__name__':'__main__'}
original_display=IPython.display.display
count=0
try:
    for cell in nb.cells:
        if cell.cell_type != 'code': continue
        count+=1
        outputs=[]
        def record_display(obj):
            if hasattr(obj,'_repr_svg_'):
                outputs.append(nbformat.v4.new_output('display_data',data={'image/svg+xml':obj._repr_svg_(),'text/plain':'<SVG chart>'},metadata={}))
            else:
                outputs.append(nbformat.v4.new_output('display_data',data={'text/plain':str(obj)},metadata={}))
        IPython.display.display=record_display
        if 'display' in namespace: namespace['display']=record_display
        stream=io.StringIO()
        with redirect_stdout(stream),redirect_stderr(stream):
            exec(compile(cell.source,f'{path.name}:cell{count}','exec'),namespace)
        if stream.getvalue(): outputs.append(nbformat.v4.new_output('stream',name='stdout',text=stream.getvalue()))
        cell.execution_count=count
        cell.outputs=outputs
finally:
    IPython.display.display=original_display
nbformat.validate(nb)
nbformat.write(nb,path)
print(f'Executed {count} code cells; all assertions passed; saved {sum(len(c.get("outputs",[])) for c in nb.cells)} outputs.')
