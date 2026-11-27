from pathlib import Path
import importlib.metadata
import sys
from PyInstaller.utils.hooks import copy_metadata

root = Path.cwd()
datas = [(str(root / 'general/recursos'), 'general/recursos'),
         (str(root / 'general/meta/windows_icons.ps1'), 'general/meta'),
         (str(Path(sys.base_prefix) / 'LICENSE.txt'), 'licenses/python'),
         (str(importlib.metadata.distribution('pygame-ce').locate_file('pygame/docs/generated/LGPL.txt')),
          'licenses/pygame-ce')]
for package in ('pygame-ce', 'numpy', 'Pillow', 'pytmx'):
    datas += copy_metadata(package)
datas += [(str(path), str(path.parent.relative_to(root)))
          for path in (root / 'niveles').rglob('*')
          if path.is_file() and path.suffix not in ('.py', '.pyc')]
a = Analysis([str(root / 'release_main.py')], pathex=[str(root)], datas=datas,
             hiddenimports=[], hookspath=[], runtime_hooks=[], excludes=[])
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='NULL', debug=False,
          strip=False, upx=False, console=False)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name='NULL')
