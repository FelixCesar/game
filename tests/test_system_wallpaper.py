import ctypes
from types import SimpleNamespace

import pygame

from general.meta import fourth_wall
from test_desktop import FakeGame


def test_background_uses_current_pcs_wallpaper_without_taking_screenshot(monkeypatch):
    expected = pygame.Surface((480, 270))
    expected.fill("green")
    calls = []
    monkeypatch.setattr(fourth_wall, "system_wallpaper", lambda size: calls.append(size) or expected)

    def no_capture(size):
        raise AssertionError("captura inesperada")

    monkeypatch.setattr(fourth_wall, "capture_desktop", no_capture)
    assert fourth_wall.desktop_background(FakeGame(False)) is expected
    assert fourth_wall.desktop_background(FakeGame(False)) is expected
    assert calls == [(480, 270), (480, 270)]


def test_wallpaper_api_reads_file_in_memory_and_preserves_aspect(monkeypatch, tmp_path):
    monkeypatch.setattr(fourth_wall.sys, "platform", "win32")
    source = pygame.Surface((80, 40))
    source.fill("green")
    source.fill("red", (0, 0, 10, 40))
    path = tmp_path / "fondo personal.png"
    pygame.image.save(source, str(path))

    class Query:
        def __call__(self, action, length, output, flags):
            assert action == 0x0073 and flags == 0
            output.value = str(path)
            return True

    monkeypatch.setattr(
        ctypes, "WinDLL", lambda *a, **k: SimpleNamespace(SystemParametersInfoW=Query()), raising=False
    )
    before = path.read_bytes()
    image = fourth_wall.system_wallpaper((40, 40))
    assert image.get_size() == (40, 40)
    assert image.get_at((0, 20))[:3] == (0, 255, 0)
    assert path.read_bytes() == before


def test_unavailable_wallpaper_falls_back_without_stopping_game(monkeypatch):
    monkeypatch.setattr(fourth_wall.sys, "platform", "other")
    assert fourth_wall.system_wallpaper((480, 270)) is None
    assert fourth_wall.desktop_background(FakeGame(False)).get_size() == (480, 270)
