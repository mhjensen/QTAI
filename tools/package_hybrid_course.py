#!/usr/bin/env python3
"""Package only intended teaching files; exclude TeX logs and Python caches."""
from pathlib import Path
import zipfile
ROOT=Path(__file__).resolve().parents[1]
DL=ROOT/'doc/web/courses/quantum-hybrid/downloads'
required=['QTAI_hybrid_workbook.pdf','QTAI_hybrid_slides.pdf','README.md','source-map.md','hybrid_core.py','frameworks.qs']
assert all((DL/p).is_file() for p in required)
target=DL/'QTAI_hybrid_teaching_package.zip'
allowed={'.pdf','.tex','.ipynb','.py','.qs','.md','.json','.csv','.txt','.svg'}
with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED) as package:
    for path in sorted(DL.rglob('*')):
        if path.is_file() and path.suffix in allowed and '__pycache__' not in path.parts:
            package.write(path,path.relative_to(DL))
print(target, target.stat().st_size, 'bytes')
