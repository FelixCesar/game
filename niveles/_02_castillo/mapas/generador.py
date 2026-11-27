"""Geometría del nivel; MapBuilder y tiles compartidos."""
from general.world.map_builder import GLITCH, MapBuilder, PLANK, ROWS, STONE, T


def level2() -> MapBuilder:
    """Castillo Sin Terminar: antorchas, pared parpadeante, 3 puzzles de Clip, guardias, arena."""
    m = MapBuilder(162)
    g = 12
    m.ground(0, 161, g, STONE, STONE)
    m.fill("solid", 0, 0, 161, 1, STONE)  # techo
    # 1. Entrada con antorchas flotantes
    m.spawn(2, g)
    m.tile_obj("sign", 5, g - 1, dialog_id="sign_castle")
    for col, row in ((10, 7), (16, 6), (22, 7)):
        m.tile_obj("enemy", col, row, kind="torch")
    m.fill("platforms", 12, 10, 14, 10, PLANK)
    m.fill("platforms", 17, 8, 19, 8, PLANK)
    m.pickup(18, 7, "fragment", "f1")
    # 2. Pared parpadeante imposible de pasar: aquí se aprende Clip
    m.tile_obj("trigger", 26, g - 2, 1, 2, event="unlock_clip")
    m.fill("glitch_walls", 30, 2, 30, g - 1, GLITCH)
    # 3a. Puzzle: atravesar una pared doble
    m.fill("glitch_walls", 38, 2, 39, g - 1, GLITCH)
    m.tile_obj("checkpoint", 44, g - 1)
    # 3b. Puzzle: atravesar el suelo hacia una sala secreta (opcional) y salir por un hueco
    m.fill("solid", 50, 13, 62, 15, 0)
    m.fill("solid", 50, g, 56, g, 0)
    m.fill("glitch_walls", 50, g, 56, g, GLITCH)
    m.fill("solid", 61, g, 62, g, 0)  # hueco de salida en el techo de la sala
    m.fill("solid", 61, 14, 62, 15, STONE)  # escalón para alcanzarlo
    m.pickup(52, 15, "fragment", "f2")
    # 3c. Puzzle: sala sellada (se entra saltando desde una cornisa alta) con salida glitch
    m.fill("solid", 66, 10, 66, g - 1, STONE)
    m.fill("solid", 67, 8, 67, g - 1, STONE)
    m.fill("solid", 68, 6, 71, g - 1, STONE)
    m.fill("glitch_walls", 83, 2, 83, g - 1, GLITCH)
    m.pickup(77, g - 1, "fragment", "f3")
    # 4. Guardias Missing y segundo checkpoint
    m.tile_obj("checkpoint", 88, g - 1)
    m.tile_obj("enemy", 96, g - 1, kind="missing_guard", patrol_min=92 * T, patrol_max=104 * T)
    m.tile_obj("enemy", 104, 6, kind="torch")
    m.fill("platforms", 116, 9, 119, 9, PLANK)
    m.tile_obj("enemy", 112, g - 1, kind="missing_guard", patrol_min=106 * T, patrol_max=122 * T)
    m.pickup(117, 8, "heart", "h1")
    # 5. Arena del Guardián de Prueba: se esconde tras un pilar glitch; sin pared a la derecha
    m.tile_obj("camera_lock", 132, 0, 30, ROWS)
    m.fill("glitch_walls", 140, 2, 140, g - 1, GLITCH)
    m.tile_obj("boss", 150, g - 2, 2, 2, kind="test_guardian", dialog_id="guardian_intro")
    m.tile_obj("exit", 160, g - 4, 2, 4, target="crash")
    return m
