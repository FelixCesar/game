"""Abre la escena adecuada para un id de nivel (Sin Conexión tiene su propia escena)."""

from src.scenes.level_scene import LevelScene
from src.scenes.offline_scene import OfflineScene


def open_level(game, level_id: str) -> LevelScene:
    if level_id == "offline":
        return OfflineScene(game, level_id)
    return LevelScene(game, level_id)
