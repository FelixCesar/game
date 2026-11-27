import io
import base64
import json
from types import SimpleNamespace

import pygame

from general.meta import windows_icons


def test_system_icons_decode_original_png_and_run_only_once(monkeypatch):
    image = pygame.Surface((32, 32), pygame.SRCALPHA)
    image.fill('red')
    output = io.BytesIO()
    pygame.image.save(image, output, 'icon.png')
    data = json.dumps({'chrome': base64.b64encode(output.getvalue()).decode('ascii')}).encode()
    calls = []
    monkeypatch.setattr(windows_icons.sys, 'platform', 'win32')
    monkeypatch.setattr(windows_icons.subprocess, 'CREATE_NO_WINDOW', 0, raising=False)
    monkeypatch.setattr(windows_icons.subprocess, 'run', lambda *a, **kw: calls.append(kw) or SimpleNamespace(stdout=data))
    windows_icons.installed_icons.cache_clear()
    try:
        icons = windows_icons.installed_icons()
        assert icons['chrome'].get_size() == (32, 32)
        assert icons['chrome'].get_at((0, 0))[:3] == (255, 0, 0)
        assert windows_icons.installed_icons() is icons and len(calls) == 1
        assert calls[0]['timeout'] == 12
    finally:
        windows_icons.installed_icons.cache_clear()


def test_unavailable_system_icons_have_empty_fallback(monkeypatch):
    monkeypatch.setattr(windows_icons.sys, 'platform', 'other')
    windows_icons.installed_icons.cache_clear()
    try:
        assert windows_icons.installed_icons() == {}
    finally:
        windows_icons.installed_icons.cache_clear()
