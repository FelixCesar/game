import hashlib,json,zipfile
from tools.clean_workspace import clean


def release(root,name):
    folder=root/'dist'/name;app=folder/'app/NULL';app.mkdir(parents=True)
    (app/'NULL.exe').write_bytes(b'compiled game')
    (folder/'work').mkdir();(folder/'work/cache.bin').write_bytes(b'regenerable')
    archive=folder/'NULL-Windows.zip'
    with zipfile.ZipFile(archive,'w') as z:z.write(app/'NULL.exe','NULL/NULL.exe')
    (folder/'build_report.json').write_text(json.dumps({'smoke':{'ok':True},'sha256':hashlib.sha256(archive.read_bytes()).hexdigest()}))
    return folder


def test_cleanup_removes_only_backed_up_copies_and_caches(tmp_path):
    old=release(tmp_path,'20261124T000000Z');latest=release(tmp_path,'20261125T000000Z')
    cache=tmp_path/'general/__pycache__';cache.mkdir(parents=True);(cache/'x.pyc').write_bytes(b'cache')
    keep=tmp_path/'.venv/__pycache__';keep.mkdir(parents=True);(keep/'x.pyc').write_bytes(b'dependency')
    (tmp_path/'general/recursos').mkdir(parents=True);(tmp_path/'general/recursos/art.png').write_bytes(b'original')
    clean(tmp_path,apply=True)
    assert not (old/'app').exists() and not (old/'work').exists()
    assert (old/'NULL-Windows.zip').is_file() and (old/'build_report.json').is_file()
    assert (latest/'app/NULL/NULL.exe').is_file() and not (latest/'work').exists()
    assert not cache.exists() and (keep/'x.pyc').is_file()
    assert (tmp_path/'general/recursos/art.png').read_bytes()==b'original'


def test_modified_old_delivery_is_preserved(tmp_path):
    old=release(tmp_path,'20261124T000000Z');release(tmp_path,'20261125T000000Z')
    (old/'app/NULL/NULL.exe').write_bytes(b'user modified')
    clean(tmp_path,apply=True)
    assert (old/'app/NULL/NULL.exe').read_bytes()==b'user modified'


def test_unsafe_archive_never_authorizes_removing_copy(tmp_path):
    old=release(tmp_path,'20261124T000000Z');release(tmp_path,'20261125T000000Z')
    archive=old/'NULL-Windows.zip'
    with zipfile.ZipFile(archive,'w') as z:z.writestr('NULL/../source.py',b'unsafe')
    (old/'build_report.json').write_text(json.dumps({'smoke':{'ok':True},'sha256':hashlib.sha256(archive.read_bytes()).hexdigest()}))
    clean(tmp_path,apply=True)
    assert (old/'app/NULL/NULL.exe').is_file()


def test_dry_run_leaves_all_files_untouched(tmp_path):
    old=release(tmp_path,'20261124T000000Z');release(tmp_path,'20261125T000000Z')
    clean(tmp_path)
    assert (old/'work/cache.bin').is_file() and (old/'app/NULL/NULL.exe').is_file()


def test_locked_cache_is_reported_and_other_caches_are_cleaned(tmp_path,monkeypatch):
    import tools.clean_workspace as module
    blocked=tmp_path/'.pytest_cache';blocked.mkdir()
    other=tmp_path/'general/__pycache__';other.mkdir(parents=True)
    (other/'x.pyc').write_bytes(b'cache')
    original=module.files
    def read(folder):
        if folder==blocked:raise PermissionError('locked')
        return original(folder)
    monkeypatch.setattr(module,'files',read)
    result=clean(tmp_path,apply=True)
    assert blocked.is_dir() and not other.exists()
    assert any(row.get('error')=='locked' for row in result['targets'])
