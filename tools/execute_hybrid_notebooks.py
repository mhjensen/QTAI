#!/usr/bin/env python3
"""Execute course notebooks in clean namespaces without a network kernel server.

Uses IPython's interactive shell (including rich output/plot capture). An error
aborts the build; every code cell receives a real execution count and outputs.
"""
from pathlib import Path
import os, sys, platform, io, base64
os.environ.setdefault('QSHARP_PYTHON_TELEMETRY','none')
os.environ.setdefault('MPLCONFIGDIR','/tmp/qtai-hybrid-mpl')
os.environ.setdefault('XDG_CACHE_HOME','/tmp/qtai-hybrid-cache')
os.environ.setdefault('IPYTHONDIR','/tmp/qtai-hybrid-ipython')
import nbformat
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from IPython.terminal.interactiveshell import TerminalInteractiveShell as InteractiveShell
from IPython.utils.capture import capture_output

ROOT=Path(__file__).resolve().parents[1]
DL=ROOT/'doc/web/courses/quantum-hybrid/downloads'
os.chdir(DL); sys.path.insert(0,str(DL))
for path in sorted(DL.glob('0[1-5]_*.ipynb')):
    nb=nbformat.read(path,as_version=4)
    InteractiveShell.clear_instance()
    shell=InteractiveShell.instance()
    shell.execution_count=1
    for cell in nb.cells:
        if cell.cell_type!='code': continue
        figure_outputs=[]
        def show_figures(*args, **kwargs):
            for number in plt.get_fignums():
                figure=plt.figure(number)
                buffer=io.BytesIO()
                figure.savefig(buffer,format='png',dpi=120,bbox_inches='tight')
                figure_outputs.append(nbformat.v4.new_output('display_data',data={
                    'image/png':base64.b64encode(buffer.getvalue()).decode('ascii'),
                    'text/plain':f'Matplotlib figure {number}'},metadata={}))
            plt.close('all')
        plt.show=show_figures
        with capture_output() as captured:
            execution=shell.run_cell(cell.source,store_history=True)
        if execution.error_before_exec or execution.error_in_exec:
            raise RuntimeError(f'{path.name}: cell {shell.execution_count-1}: {execution.error_before_exec or execution.error_in_exec}')
        cell.execution_count=shell.execution_count-1
        cell.outputs=[]
        if captured.stdout: cell.outputs.append(nbformat.v4.new_output('stream',name='stdout',text=captured.stdout))
        if captured.stderr: cell.outputs.append(nbformat.v4.new_output('stream',name='stderr',text=captured.stderr))
        for output in captured.outputs:
            cell.outputs.append(nbformat.v4.new_output('display_data',data=output.data,metadata=output.metadata))
        cell.outputs.extend(figure_outputs)
    nb.metadata.language_info.version=platform.python_version()
    nbformat.validate(nb)
    nbformat.write(nb,path)
    print(path.name, 'executed',sum(v.cell_type=='code' for v in nb.cells),'cells',flush=True)
