"""El lanzador aísla el guardado y restaura el entorno de quien lo llama."""
import os
from pathlib import Path
import subprocess
import sys

import pytest


@pytest.mark.skipif(sys.platform != 'win32', reason='Lanzador de Windows')
def test_playtest_launcher_isolates_save(tmp_path):
    root = Path(__file__).resolve().parents[1]
    bundle = tmp_path / 'carpeta con espacios'
    bundle.mkdir()
    (bundle / 'NULL.exe').touch()
    roaming = tmp_path / 'roaming'
    real_save = roaming / 'NULL/save.json'
    real_save.parent.mkdir(parents=True)
    real_save.write_bytes(b'partida habitual intacta')
    probe = bundle / 'probe.py'
    probe.write_text(
        'import os, sys\nfrom pathlib import Path\n'
        f'sys.path.insert(0, {str(root)!r})\n'
        'if len(sys.argv) > 1:\n'
        '    Path(sys.argv[1]).write_text(os.environ["NULL_SAVE_DIR"])\n'
        'else:\n'
        '    from general.core import save\n'
        '    assert save.write(save.DEFAULTS)\n', encoding='utf-8')
    launcher = bundle / 'PROBAR_DEMO.bat'
    template = (root / 'tools/PROBAR_DEMO.bat').read_text(encoding='utf-8')
    launcher.write_text(template.replace('\n"%~dp0NULL.exe"\n',
                        f'\n"{sys.executable}" "{probe}"\n'), encoding='utf-8')
    restored = tmp_path / 'restored.txt'
    driver = tmp_path / 'driver.cmd'
    driver.write_text(f'@echo off\nset "NULL_SAVE_DIR=sentinel"\n'
                      f'call "{launcher}"\nif errorlevel 1 exit /b 1\n'
                      f'"{sys.executable}" "{probe}" "{restored}"\n', encoding='utf-8')
    environment = dict(os.environ, APPDATA=str(roaming))
    subprocess.run(['cmd.exe', '/d', '/c', str(driver)], env=environment,
                   check=True, timeout=20, creationflags=subprocess.CREATE_NO_WINDOW)
    assert (roaming / 'NULL/perfil_pruebas/save.json').is_file()
    assert real_save.read_bytes() == b'partida habitual intacta'
    assert restored.read_text() == 'sentinel'
