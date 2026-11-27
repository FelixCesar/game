"""Abre la escena adecuada para un id de nivel (Sin Conexión tiene su propia escena)."""

from general.scenes.level_scene import LevelScene
from niveles._07_chrome.escena import OfflineScene


def open_level(game, level_id: str) -> LevelScene:
    if level_id == 'youtube':
        from niveles._14_youtube.escena import YouTubeScene
        return YouTubeScene(game,level_id)
    if level_id == 'whatsapp':
        from niveles._13_whatsapp.escena import WhatsAppScene
        return WhatsAppScene(game,level_id)
    if level_id == 'explorer':
        from niveles._12_explorador.escena import ExplorerScene
        return ExplorerScene(game,level_id)
    if level_id == 'missing':
        from niveles._03_mazmorra.escena import DungeonScene
        return DungeonScene(game,level_id)
    if level_id == 'sandbox':
        from niveles._04_bastidores.escena import SandboxScene
        return SandboxScene(game,level_id)
    if level_id == 'root':
        from niveles._15_umbral.escena import ThresholdScene
        return ThresholdScene(game, level_id)
    if level_id == 'spotify':
        from niveles._11_spotify.escena import SpotifyScene
        return SpotifyScene(game,level_id)
    if level_id == "recycle":
        from niveles._10_papelera.escena import RecycleScene
        return RecycleScene(game,level_id)
    if level_id == "excel":
        from niveles._09_excel.escena import ExcelScene
        return ExcelScene(game,level_id)
    if level_id == "word":
        from niveles._08_word.escena import WordScene
        return WordScene(game, level_id)
    if level_id == "offline":
        return OfflineScene(game, level_id)
    return LevelScene(game, level_id)
