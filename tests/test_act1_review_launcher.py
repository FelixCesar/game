import json
import os
from pathlib import Path
import subprocess
import sys
import pytest


@pytest.mark.parametrize('launcher_name,level_id,profile', [('PROBAR_ACTO1.bat','missing','revision_acto1'),('PROBAR_EXPLORADOR.bat','explorer','revision_explorador_v2'),('PROBAR_WHATSAPP.bat','whatsapp','revision_chat_v2'),('PROBAR_YOUTUBE.bat','youtube','revision_video_v2'),('PROBAR_UMBRAL.bat','root','revision_umbral_virus_v1'),('PROBAR_FINAL.bat','root','revision_regreso_v1')])
@pytest.mark.skipif(sys.platform!='win32',reason='Lanzador Windows')
def test_review_starts_in_target_and_never_overwrites_existing_progress(tmp_path,launcher_name,level_id,profile):
    root = Path(__file__).resolve().parents[1]
    folder = tmp_path/'version con espacios'
    folder.mkdir()
    (folder/'NULL.exe').touch()
    probe = folder/'probe.py'
    probe.write_text('import os,json\nfrom pathlib import Path\n'
                     'p=Path(os.environ["NULL_SAVE_DIR"])/"save.json"\n'
                     'data=json.loads(p.read_text())\n'
                     f'assert data["level"]=="{level_id}" and "clip" in data["glitches"]\n'
                     'data["flags"]=["conservado"]\np.write_text(json.dumps(data))\n','utf-8')
    script = (root/'tools'/launcher_name).read_text('utf-8')
    script = script.replace('\n"%~dp0NULL.exe"\n',f'\n"{sys.executable}" "{probe}"\n')
    launcher = folder/launcher_name
    launcher.write_text(script,'utf-8')
    roaming = tmp_path/'roaming'
    real = roaming/'NULL/save.json'
    real.parent.mkdir(parents=True)
    real.write_bytes(b'partida habitual')
    env = dict(os.environ,APPDATA=str(roaming))
    subprocess.run(['cmd.exe','/d','/c',str(launcher)],env=env,check=True,timeout=20,creationflags=subprocess.CREATE_NO_WINDOW)
    review = roaming/'NULL'/profile/'save.json'
    saved = review.read_bytes()
    probe.write_text('import os\nfrom pathlib import Path\n'
                     f'assert (Path(os.environ["NULL_SAVE_DIR"])/"save.json").read_bytes()=={saved!r}\n','utf-8')
    subprocess.run(['cmd.exe','/d','/c',str(launcher)],env=env,check=True,timeout=20,creationflags=subprocess.CREATE_NO_WINDOW)
    assert real.read_bytes()==b'partida habitual'
    assert json.loads(review.read_text())['flags']==['conservado']
