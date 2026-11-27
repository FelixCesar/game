"""Extrae el ZIP en una ruta con espacios y arranca su exe fuera del proyecto."""
import argparse,hashlib,json,subprocess,tempfile,zipfile
from pathlib import Path,PurePosixPath


def verify(release):
    release=release.resolve();report=json.loads((release/'build_report.json').read_text(encoding='utf-8'))
    archive=release/'NULL-Windows.zip'
    with archive.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==report['sha256']
    with tempfile.TemporaryDirectory(prefix='NULL portable check ') as temporary:
        target=Path(temporary).resolve()
        temporary_root=Path(tempfile.gettempdir()).resolve()
        assert target.is_relative_to(temporary_root) and target!=temporary_root
        assert not target.is_relative_to(Path(__file__).resolve().parents[1])
        with zipfile.ZipFile(archive) as z:
            for member in z.namelist():
                path=PurePosixPath(member)
                assert not path.is_absolute() and '..' not in path.parts and path.parts[0]=='NULL'
                assert '\\' not in member and ':' not in member
            assert {'NULL/NULL.exe','NULL/PROBAR_DEMO.bat','NULL/PROBAR_FINAL.bat'}<=set(z.namelist())
            catalog_name = 'NULL/_internal/niveles/recursos.json'
            catalog = json.loads(z.read(catalog_name))
            assert catalog and all('NULL/_internal/' + path in z.namelist()
                                   for path in catalog.values())
            for suffix in ('licenses/python/LICENSE.txt','licenses/pygame-ce/LGPL.txt',
                           'licenses/pyinstaller/COPYING.txt','general/recursos/art/efectos/pixelfx/LICENSE.txt'):
                assert any(name.endswith(suffix) for name in z.namelist()),suffix
            z.extractall(target)
        smoke=release/'portable_smoke.json'
        subprocess.run([str(target/'NULL/NULL.exe'),'--smoke-test',str(smoke)],
                       cwd=target,check=True,timeout=120)
        data=json.loads(smoke.read_text(encoding='utf-8'))
        assert data['ok'] and data['frozen'] and not data['debug'] and len(data['levels'])==14
        for name in ('PROBAR_DEMO.bat','PROBAR_ACTO1.bat','PROBAR_EXPLORADOR.bat',
                     'PROBAR_WHATSAPP.bat','PROBAR_YOUTUBE.bat','PROBAR_UMBRAL.bat','PROBAR_FINAL.bat'):
            assert (target/'NULL'/name).is_file()
        # Solo se elimina la extracción temporal propia, fuera de los datos del usuario.
        assert target.resolve().is_relative_to(temporary_root) and target.name.startswith('NULL portable check ')
    result={'ok':True,'archive_sha256':report['sha256'],'extracted_path_with_spaces':True,
            'outside_project_cwd':True,'levels':data['levels'],'debug':data['debug'],
            'license_files_checked':['Python','pygame-ce','PyInstaller','PixelFX']}
    (release/'portable_report.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2));return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('release',type=Path)
    verify(parser.parse_args().release)
