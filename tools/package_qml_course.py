#!/usr/bin/env python3
"""Package the self-contained downloadable teaching files, excluding build logs."""
from pathlib import Path
import zipfile
ROOT=Path(__file__).resolve().parents[1];DL=ROOT/'doc/web/courses/exploring-qml/downloads'
allowed={'.pdf','.tex','.ipynb','.py','.npz','.json','.svg','.md','.txt'}
files=sorted(p for p in DL.iterdir() if p.suffix in allowed and p.is_file())
with zipfile.ZipFile(DL/'QTAI_QML_teaching_package.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in files:z.write(p,p.name)
print('Packaged',len(files),'teaching files.')
