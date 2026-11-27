"""Punto de entrada de NULL."""

import logging

from general.core.game import Game
from general.scenes.loading_scene import LoadingScene

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    game = Game()
    game.scenes.push(LoadingScene(game, "menu"))
    game.run()
