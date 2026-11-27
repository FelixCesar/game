"""Geometría del nivel; MapBuilder y tiles compartidos."""
from general.world.map_builder import MapBuilder, STRUCK, T, TEXT


def notepad() -> MapBuilder:
    """Bloc de Notas (vertical, de abajo hacia arriba): párrafos, persecución del Cursor de
    texto, palabras tachadas (glitch) y la sala de la contraseña GUARDAR."""
    m = MapBuilder(30, 120)
    bottom = 119
    m.fill("solid", 0, 0, 0, bottom, TEXT)  # márgenes
    m.fill("solid", 29, 0, 29, bottom, TEXT)
    m.fill("solid", 0, 0, 29, 0, TEXT)
    m.fill("solid", 1, bottom, 28, bottom, TEXT)
    m.spawn(3, bottom)
    for i,row in enumerate(range(117,79,-2)):
        left,right=(2,14) if i%2==0 else (13,27)
        m.fill('platforms',left,row,right,row,TEXT)
    for col,row in ((8,111),(21,103),(8,93),(21,85)):
        m.tile_obj('enemy',col,row-1,kind='letter')
    m.fill('platforms',1,99,28,99,TEXT)
    m.tile_obj('checkpoint',3,98)
    m.fill('platforms',1,79,28,79,TEXT)
    m.tile_obj('checkpoint',3,78)
    m.pickup(24,98,'heart','h_draft')
    # 1. Párrafos en zigzag con Letras sueltas
    for i, row in enumerate(range(77, 56, -2)):
        x0, x1 = (2, 13) if i % 2 == 0 else (15, 27)
        m.fill("platforms", x0, row, x1, row, TEXT)
    for col, row in ((8, 73), (20, 67), (8, 61)):
        m.tile_obj("enemy", col, row - 1, kind="letter")
    m.pickup(27, 70, "fragment", "f1")
    m.fill("platforms", 1, 55, 28, 55, TEXT)
    m.tile_obj("checkpoint", 3, 54)
    # 2. Persecución: el Cursor de texto sube desde abajo borrando líneas hasta la fila 32
    m.tile_obj("trigger", 1, 52, 28, 1, event="start_chase")
    m.obj("chaser", T, 60 * T, 28 * T, T, speed=30, stop_y=32 * T)
    for i, row in enumerate(range(53, 32, -2)):
        x0, x1 = (1, 7) if i % 2 == 0 else (6, 12)
        m.fill("platforms", x0, row, x1, row, TEXT)
    m.pickup(1, 36, "fragment", "f2")
    # 3. Palabras tachadas: la subida sigue al otro lado de un muro glitch
    m.fill("platforms", 1, 31, 13, 31, TEXT)
    m.tile_obj("checkpoint", 3, 30)
    m.fill("platforms", 1, 29, 13, 29, TEXT)
    m.fill("glitch_walls", 14, 20, 14, 32, STRUCK)
    m.fill("platforms", 15, 29, 28, 29, TEXT)
    for row, (x0, x1) in ((27, (20, 28)), (25, (15, 23)), (23, (20, 28)), (21, (15, 23))):
        m.fill("platforms", x0, row, x1, row, TEXT)
    m.fill("platforms", 25, 20, 28, 20, TEXT)
    m.tile_obj('camera_lock',0,0,30,20)
    m.tile_obj('boss',24,16,2,2,kind='supressor')
    m.tile_obj('checkpoint',28,17)
    m.pickup(25,17,'heart','h_supressor')
    # 4. Sala final: el Supresor bloquea la ultima R
    m.fill("solid", 1, 18, 22, 18, TEXT)
    m.fill("platforms", 23, 18, 28, 18, TEXT)
    for order, (letter, col) in enumerate(zip("GUARDAR", (10, 16, 7, 22, 13, 19, 4))):
        m.tile_obj("letter_key", col, 17, letter=letter, order=order)
    m.tile_obj("sign", 26, 17, dialog_id="notepad_door")
    m.tile_obj("exit", 1, 14, 2, 4, target="desktop")
    m.fill("platforms", 24, 12, 27, 12, TEXT)
    m.pickup(26, 11, "fragment", "f3")
    return m
