"""Punto de entrada de NULL."""

import logging

from src.core.game import Game
from src.scenes.title_scene import TitleScene

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    game = Game()
    game.scenes.push(TitleScene(game))
    game.run()
