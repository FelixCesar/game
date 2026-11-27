"""Geometría del nivel; MapBuilder y tiles compartidos."""
from general.world.map_builder import HAZARD, MapBuilder, PLANK, STONE, T


def level1() -> MapBuilder:
    """Pradera Real (tutorial): aldea, saltos, hueco de dash, murciélagos, puente sin terminar."""
    m = MapBuilder(120)
    g = 14  # fila del suelo
    # 1. Aldea
    m.ground(0, 22, g)
    m.spawn(3, g)
    m.pickup(1, g - 2, "fragment", "f1")  # detrás de la aldea
    m.tile_obj("npc", 8, g - 1, kind="lorem", dialog_id="lorem")
    m.tile_obj("sign", 15, g - 1, dialog_id="sign_todo_enemy")
    m.tile_obj("enemy", 20, g - 1, kind="slime", patrol_min=17 * T, patrol_max=21 * T)
    # 2. Saltos simples y slimes
    m.ground(25, 32, g)
    m.ground(35, 47, g)
    m.fill("platforms", 27, 12, 30, 12, PLANK)
    m.fill("platforms", 32, 10, 35, 10, PLANK)
    m.fill("platforms", 38, 8, 40, 8, PLANK)  # la "nube"
    m.pickup(39, 7, "fragment", "f2")
    m.tile_obj("enemy", 29, g - 1, kind="slime", patrol_min=25 * T, patrol_max=31 * T)
    m.tile_obj("enemy", 43, g - 1, kind="slime", patrol_min=36 * T, patrol_max=46 * T)
    # 3. Hueco de 6 tiles: solo con salto + dash
    m.tile_obj("sign", 45, g - 1, dialog_id="sign_dash")
    m.ground(54, 74, g)
    # 4. Murciélagos, pinchos y primer checkpoint
    m.tile_obj("checkpoint", 56, g - 1)
    m.fill("hazards", 66, g - 1, 67, g - 1, HAZARD)
    m.tile_obj("enemy", 63, 9, kind="bat")
    m.tile_obj("enemy", 71, 8, kind="bat")
    m.ground(75, 76, g + 1)  # hoyo escondido de un tile
    m.pickup(75, g, "fragment", "f3")
    m.ground(77, 101, g)
    m.fill("solid", 84, 12, 86, 13, STONE)
    m.tile_obj("enemy", 92, g - 1, kind="slime", patrol_min=88 * T, patrol_max=100 * T)
    # 5. Puente sin terminar (faltan tablas) hasta la salida
    m.tile_obj("sign", 99, g - 1, dialog_id="sign_bridge")
    m.fill("solid", 102, g, 113, g, PLANK)
    m.fill("solid", 106, g, 106, g, 0)
    m.fill("solid", 110, g, 110, g, 0)
    m.ground(114, 119, g)
    m.tile_obj("exit", 118, g - 4, 2, 4, target="level2")
    return m
