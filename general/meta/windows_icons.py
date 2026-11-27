"""Iconos originales instalados en este equipo; solo se guardan en memoria."""

import base64
import io
import json
import logging
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import pygame


@lru_cache(maxsize=1)
def installed_icons():
    if sys.platform != 'win32':
        return {}
    try:
        script = Path(__file__).with_suffix('.ps1').read_text('utf-8')
        result = subprocess.run(['powershell.exe', '-NoProfile', '-NonInteractive', '-Command', script],
                                capture_output=True, timeout=12, check=True,
                                creationflags=subprocess.CREATE_NO_WINDOW)
        data = json.loads(result.stdout.decode('utf-8-sig'))
        if not isinstance(data, dict):
            return {}
        icons = {}
        for name, encoded in data.items():
            if not isinstance(encoded, str) or len(encoded) > 2_000_000:
                continue
            image = pygame.image.load(io.BytesIO(base64.b64decode(encoded, validate=True)))
            if 0 < min(image.get_size()) <= max(image.get_size()) <= 256:
                icons[name] = image
        return icons
    except (OSError, subprocess.SubprocessError, ValueError, pygame.error) as error:
        logging.getLogger(__name__).info('Iconos del sistema no disponibles: %s', type(error).__name__)
        return {}
