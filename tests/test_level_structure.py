"""La organización física debe conservar todos los recursos y mapas."""
from pathlib import Path

from general.core.resources import CATALOG, PROJECT_ROOT, SHARED_ROOT, map_path, resource_path, resource_file


def test_level_resources_exist_inside_their_owner():
    assert CATALOG
    for logical, relative in CATALOG.items():
        assert relative.startswith(('niveles/', 'general/recursos/'))
        owner = PROJECT_ROOT / 'niveles' if relative.startswith('niveles/') else SHARED_ROOT
        assert (PROJECT_ROOT / relative).resolve().is_relative_to(owner)
        assert resource_path(logical).is_file(), logical
        assert not (PROJECT_ROOT / 'assets' / logical).exists(), logical
        if resource_path(logical) != SHARED_ROOT / logical:
            assert not (SHARED_ROOT / logical).exists(), logical


def test_folders_follow_the_player_route():
    expected = ('inicio', 'pradera', 'castillo', 'mazmorra', 'bastidores', 'escritorio',
                'bloc', 'chrome', 'word', 'excel', 'papelera', 'spotify', 'explorador',
                'whatsapp', 'youtube', 'umbral', 'regreso')
    actual = sorted(path.name for path in (PROJECT_ROOT / 'niveles').iterdir()
                    if path.is_dir() and (path / 'config.py').is_file())
    assert actual == [f'_{index:02d}_{name}' for index, name in enumerate(expected)]


def test_shared_characters_and_level_images_have_their_owner():
    assert resource_path('art/personajes/hombre_caminar_fuente_v1.png').is_relative_to(SHARED_ROOT)
    assert resource_path('art/personajes/mujer_caminar_fuente_v1.png').is_relative_to(SHARED_ROOT)
    assert resource_path('art/escritorio/cursor_fuente_v1.png').is_relative_to(SHARED_ROOT)
    assert resource_path('ui/icon_chrome.png').is_relative_to(PROJECT_ROOT / 'niveles/_05_escritorio')
    assert resource_path('art/campaign/bastidores_v1.png').is_relative_to(PROJECT_ROOT / 'niveles/_04_bastidores')
    assert resource_path('art/escritorio/cursor_virus_v1.png').is_relative_to(PROJECT_ROOT / 'niveles/_15_umbral')


def test_custom_resource_root_stays_local(tmp_path):
    assert resource_path('art/pradera/fondo_v1.png', tmp_path) == tmp_path / 'art/pradera/fondo_v1.png'
    assert resource_file(tmp_path, 'intro_room.wav') == tmp_path / 'intro_room.wav'


def test_meadow_and_castle_maps_have_their_own_folders():
    assert map_path('level1.tmx').is_relative_to(PROJECT_ROOT / 'niveles/_01_pradera')
    assert map_path('level2.tmx').is_relative_to(PROJECT_ROOT / 'niveles/_02_castillo')


def test_relocated_maps_keep_valid_tileset_paths():
    from xml.etree import ElementTree
    for logical in CATALOG:
        if not logical.startswith('maps/'):
            continue
        path = resource_path(logical)
        for image in ElementTree.parse(path).iter('image'):
            assert (path.parent / image.attrib['source']).is_file(), logical


def test_each_map_generator_still_builds_its_geometry():
    from tools.build_maps import MAPS
    for name, generate in MAPS.items():
        builder = generate()
        assert builder.cols > 0 and builder.rows > 0, name
        assert '<map ' in builder.tmx(), name
