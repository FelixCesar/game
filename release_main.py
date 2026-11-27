"""Entrada de distribución; la prueba integrada usa una partida temporal."""
import json
import os
from pathlib import Path
import sys
import tempfile

import settings


def smoke_test() -> dict:
    os.environ['SDL_VIDEODRIVER'] = 'dummy'
    os.environ['SDL_AUDIODRIVER'] = 'dummy'
    os.environ['NULL_SAVE_DIR'] = tempfile.mkdtemp(prefix='null_release_smoke_')
    import pygame
    from general.core.game import Game
    from general.scenes.levels import open_level
    from general.meta import windows_icons

    game = Game()
    checked = []
    try:
        assert not settings.DEPURACION
        assert (Path(windows_icons.__file__).with_suffix('.ps1')).is_file()
        for level_id in settings.NIVELES:
            level = open_level(game, level_id)
            game.scenes.replace(level)
            assert level.draw_presentation(game.presentation), f'Arte no disponible: {level_id}'
            level.draw(game.surface)
            checked.append(level_id)
        return dict(ok=True, frozen=bool(getattr(sys, 'frozen', False)), debug=settings.DEPURACION,
                    levels=checked, size=game.presentation.get_size(), driver=pygame.display.get_driver())
    finally:
        pygame.quit()


def main() -> int:
    settings.DEPURACION = False
    if len(sys.argv) == 3 and sys.argv[1] == '--smoke-test':
        try:
            report = smoke_test()
        except Exception as error:
            report = dict(ok=False, error=f'{type(error).__name__}: {error}')
        Path(sys.argv[2]).write_text(json.dumps(report, indent=2), encoding='utf-8')
        return 0 if report['ok'] else 1
    from general.core.game import Game
    from general.scenes.loading_scene import LoadingScene
    game = Game()
    game.scenes.push(LoadingScene(game, 'menu'))
    game.run()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
