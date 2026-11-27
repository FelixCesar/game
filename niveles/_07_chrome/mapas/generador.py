"""Geometría del nivel; MapBuilder y tiles compartidos."""
from general.world.map_builder import DESERT, GLITCH, MapBuilder, PLANK, ROWS


def offline() -> MapBuilder:
    """Sin Conexión: ~90 s de corredor con cactus y pterodáctilos, muro de cactus glitch y arena."""
    import random

    wall, arena = 735, 737
    m = MapBuilder(arena + 32)
    g = 14
    m.fill("solid", 0, g, m.cols - 1, g, DESERT)
    m.spawn(3, g)
    fragments = (100, 350, 620)
    rng = random.Random(7)  # diseño fijo: la misma semilla da siempre el mismo corredor
    col = 18
    while col < 706:
        if all(abs(col - f) > 4 for f in fragments) and not any(a<=col<=b for a,b in ((220,245),(460,485),(690,715))):
            if rng.random() < 0.25:  # pterodáctilo bajo (hay que saltar) o alto (no saltar)
                m.tile_obj("enemy", col, 13 if rng.random() < 0.5 else 11, kind="pterodactyl")
            else:
                for c in range(rng.choice((1, 1, 2))):
                    m.tile_obj("enemy", col + c, g - 1, kind="cactus")
        col += rng.randint(14, 22)
    for i, f in enumerate(fragments, 1):
        m.pickup(f, 11, "fragment", f"f{i}")
    m.tile_obj("checkpoint", 240, g - 1)
    m.tile_obj('checkpoint',480,g-1)
    m.tile_obj("checkpoint",710,g-1)
    for col in (230,470,700):
        m.pickup(col,g-1,'heart',f'h{col}')
    m.tile_obj("trigger", 715, 0, 1, g, event="glitch_hint")
    m.fill("glitch_walls", wall, 2, wall, g - 1, GLITCH)  # muro de cactus: solo con Clip
    # Arena del Dinosaurio
    m.tile_obj("trigger", arena + 1, 0, 1, g, event="stop_autoscroll")
    m.tile_obj("camera_lock", arena, 0, 30, ROWS)
    m.fill("solid", arena + 30, 0, m.cols - 1, g - 1, DESERT)  # pared derecha
    m.tile_obj("boss", arena + 19, g - 3, 3, 3, kind="chrome_dino", dialog_id="dino_intro")
    m.tile_obj("antenna", arena + 4, g - 1, order=0)
    m.fill("platforms", arena + 12, 12, arena + 16, 12, PLANK)
    m.tile_obj("antenna", arena + 14, 11, order=1)
    m.tile_obj("antenna", arena + 26, g - 1, order=2)
    return m
