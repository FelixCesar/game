"""Limpia cachés y copias extraídas antiguas, conservando ZIPs y la última entrega."""
import argparse,hashlib,json,os,re,shutil,stat,zipfile
from collections.abc import Iterator
from pathlib import Path,PurePosixPath


def linked(path: Path) -> bool:
    attributes=getattr(path.lstat(),'st_file_attributes',0)
    return path.is_symlink() or bool(attributes & getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',0))


def files(folder: Path) -> list[Path]:
    result=[]
    def fail(error: OSError) -> None:raise error
    for base,dirs,names in os.walk(folder,followlinks=False,onerror=fail):
        for name in dirs+names:
            path=Path(base)/name
            if linked(path):raise ValueError('Enlace encontrado: '+str(path))
        result.extend(Path(base)/name for name in names)
    return result


def same_backup(release: Path) -> bool:
    archive=release/'NULL-Windows.zip';app=release/'app'
    try:
        report=json.loads((release/'build_report.json').read_text(encoding='utf-8'))
        if not report['smoke']['ok']:return False
        with archive.open('rb') as stream:
            if hashlib.file_digest(stream,'sha256').hexdigest()!=report['sha256']:return False
        with zipfile.ZipFile(archive) as z:
            members=[m for m in z.infolist() if not m.is_dir()]
            names=[m.filename for m in members]
            if len(names)!=len(set(names)):return False
            for name in names:
                parts=PurePosixPath(name)
                if parts.is_absolute() or '..' in parts.parts or parts.parts[0]!='NULL' or '\\' in name or ':' in name:return False
            if set(names)!={p.relative_to(app).as_posix() for p in files(app)}:return False
            for member in members:
                live=app/member.filename
                if live.stat().st_size!=member.file_size:return False
                with z.open(member) as backup,live.open('rb') as stream:
                    while block:=backup.read(1024*1024):
                        if stream.read(len(block))!=block:return False
                    if stream.read(1):return False
        return True
    except (OSError,ValueError,KeyError,zipfile.BadZipFile):return False


def remove(folder: Path,root: Path,apply: bool,rows: list[dict]) -> None:
    if not folder.exists():return
    resolved=folder.resolve()
    if resolved==root or not resolved.is_relative_to(root):raise ValueError('Destino fuera del proyecto')
    for parent in (folder,*folder.parents):
        if parent==root:break
        if linked(parent):raise ValueError('Destino enlazado')
    try:
        contents=files(folder)
        row={'path':folder.relative_to(root).as_posix(),'files':len(contents),
             'bytes':sum(p.stat().st_size for p in contents),'applied':apply}
        if apply:shutil.rmtree(folder)
    except OSError as error:
        row={'path':folder.relative_to(root).as_posix(),'files':0,'bytes':0,
             'applied':False,'error':str(error)}
    rows.append(row)


def cache_directories(root: Path) -> Iterator[Path]:
    for base,dirs,_ in os.walk(root,followlinks=False):
        for name in list(dirs):
            path=Path(base)/name
            if name in ('.git','.venv','venv','node_modules','dist','assets','recursos') or linked(path):
                dirs.remove(name)
            elif name in ('__pycache__','.pytest_cache','.mypy_cache','.ruff_cache') or path==root/'tasks/evidence/d12_pytest_cache':
                dirs.remove(name);yield path


def clean(root: Path,apply: bool=False) -> dict:
    root=Path(root).resolve();rows=[];preserved=[]
    releases=sorted(p for p in (root/'dist').iterdir()
                    if re.fullmatch(r'\d{8}T\d{6}Z',p.name) and p.is_dir() and not linked(p)) if (root/'dist').is_dir() else []
    verified=[]
    for release in releases:
        try:
            report=json.loads((release/'build_report.json').read_text(encoding='utf-8'))
            if report['smoke']['ok'] and (release/'app/NULL/NULL.exe').is_file() and (release/'NULL-Windows.zip').is_file():verified.append(release)
        except (OSError,ValueError,KeyError):pass
    latest=verified[-1] if verified else None
    for release in releases:
        if release!=latest and (release/'app').is_dir():
            print('Comprobando respaldo:',release.name,flush=True)
            if same_backup(release):remove(release/'app',root,apply,rows)
            else:preserved.append({'path':release.relative_to(root).as_posix(),'reason':'Copia modificada, respaldo ausente o no coincidente'})
        for name in ('work','cache'):remove(release/name,root,apply,rows)
    for path in cache_directories(root):remove(path,root,apply,rows)
    return {'applied':apply,'latest_preserved':latest.name if latest else None,
            'files':sum(r['files'] for r in rows),'logical_bytes':sum(r['bytes'] for r in rows),
            'targets':rows,'preserved':preserved}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply',action='store_true',help='Aplicar la limpieza; sin esta opción solo informa')
    args=parser.parse_args();root=Path(__file__).resolve().parents[1]
    result=clean(root,apply=args.apply)
    report=root/'dist/cleanup_report.json';report.parent.mkdir(parents=True,exist_ok=True)
    report.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ('targets','preserved')},indent=2))
    print('Copias conservadas por diferencias:',len(result['preserved']))
    errors=[row for row in result['targets'] if row.get('error')]
    print('Rutas bloqueadas:',len(errors))
