"""Construye una carpeta Windows nueva, verifica el exe y crea un ZIP comprobado."""
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def build() -> Path:
    if sys.platform != 'win32':
        raise RuntimeError('La distribución Windows debe construirse en Windows')
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    release = ROOT / 'dist' / stamp
    release.mkdir(parents=True, exist_ok=False)
    environment = os.environ.copy()
    environment['PYINSTALLER_CONFIG_DIR'] = str(release / 'cache')
    subprocess.run([sys.executable, '-m', 'PyInstaller', '--distpath', str(release / 'app'),
                    '--workpath', str(release / 'work'), str(ROOT / 'NULL.spec')], cwd=ROOT,
                   env=environment, check=True)
    bundle = release / 'app/NULL'
    shutil.copy2(ROOT / 'JUGAR_DISTRIBUCION.txt', bundle / 'LEEME.txt')
    shutil.copy2(ROOT / 'tools/PROBAR_DEMO.bat', bundle / 'PROBAR_DEMO.bat')
    shutil.copy2(ROOT / 'tools/PROBAR_ACTO1.bat', bundle / 'PROBAR_ACTO1.bat')
    shutil.copy2(ROOT / 'tools/PROBAR_EXPLORADOR.bat', bundle / 'PROBAR_EXPLORADOR.bat')
    shutil.copy2(ROOT / 'tools/PROBAR_WHATSAPP.bat', bundle / 'PROBAR_WHATSAPP.bat')
    shutil.copy2(ROOT / 'tools/PROBAR_YOUTUBE.bat', bundle / 'PROBAR_YOUTUBE.bat')
    shutil.copy2(ROOT / 'tools/PROBAR_UMBRAL.bat', bundle / 'PROBAR_UMBRAL.bat')
    shutil.copy2(ROOT / 'tools/PROBAR_FINAL.bat', bundle / 'PROBAR_FINAL.bat')
    distribution = importlib.metadata.distribution('pyinstaller')
    license_file = next(path for path in distribution.files if str(path).endswith('/licenses/COPYING.txt'))
    notices = bundle / '_internal/licenses/pyinstaller'
    notices.mkdir(parents=True, exist_ok=True)
    shutil.copy2(distribution.locate_file(license_file), notices / 'COPYING.txt')
    executable = bundle / 'NULL.exe'
    smoke = release / 'smoke.json'
    subprocess.run([str(executable), '--smoke-test', str(smoke)], cwd=release, check=True, timeout=120)
    result = json.loads(smoke.read_text(encoding='utf-8'))
    assert result['ok'] and result['frozen'] and result['debug'] is False
    archive = release / 'NULL-Windows.zip'
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as output:
        for path in sorted(bundle.rglob('*')):
            if path.is_file():
                output.write(path, Path('NULL') / path.relative_to(bundle))
    with zipfile.ZipFile(archive) as output:
        assert output.testzip() is None and 'NULL/NULL.exe' in output.namelist()
    with archive.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    report = dict(executable=str(executable), archive=str(archive), bytes=archive.stat().st_size,
                  sha256=digest, pyinstaller=importlib.metadata.version('pyinstaller'), smoke=result)
    (release / 'build_report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))
    return archive


if __name__ == '__main__':
    build()
