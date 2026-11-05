"""Genera los mapas de assets/maps/ desde código, tramo a tramo.

Uso: python tools/build_maps.py
Sobrescribe los .tmx. Si editas un mapa a mano en Tiled, quítalo de MAPS para no perder los cambios.
Coordenadas en tiles (columna, fila) salvo donde se indica px.
"""

from pathlib import Path

T = 16
ROWS = 17
# gid del tileset placeholder (orden de tools/gen_placeholders.py)
GRASS, DIRT, STONE, GLITCH, HAZARD, PLANK, TEXT, STRUCK, DESERT = range(1, 10)
TILECOUNT = 9
LAYERS = ("background", "solid", "platforms", "glitch_walls", "hazards", "foreground")
MAPS_DIR = Path(__file__).resolve().parent.parent / "assets" / "maps"


class MapBuilder:
    def __init__(self, cols: int, rows: int = ROWS) -> None:
        self.cols = cols
        self.rows = rows
        self.grid = {name: [[0] * cols for _ in range(rows)] for name in LAYERS}
        self.objects: list[tuple[str, int, int, int, int, dict]] = []

    def fill(self, layer: str, x0: int, y0: int, x1: int, y1: int, gid: int) -> None:
        """Rellena el rectángulo de tiles [x0..x1] × [y0..y1] (inclusivo); gid 0 borra."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.grid[layer][y][x] = gid

    def ground(self, x0: int, x1: int, top: int, top_gid: int = GRASS, fill_gid: int = DIRT):
        self.fill("solid", x0, top, x1, top, top_gid)
        self.fill("solid", x0, top + 1, x1, self.rows - 1, fill_gid)

    def obj(self, obj_type: str, x: int, y: int, w: int = T, h: int = T, **props) -> None:
        """Objeto en px. `obj_type` es el tipo de Tiled; `kind` y demás van como propiedades."""
        self.objects.append((obj_type, x, y, w, h, props))

    def tile_obj(self, obj_type: str, col: int, row: int, w: int = 1, h: int = 1, **props):
        self.obj(obj_type, col * T, row * T, w * T, h * T, **props)

    def pickup(self, col: int, row: int, kind: str, pickup_id: str) -> None:
        self.obj("pickup", col * T + 2, row * T + 2, 12, 12, kind=kind, pickup_id=pickup_id)

    def spawn(self, col: int, ground_row: int) -> None:
        self.obj("player_spawn", col * T, ground_row * T - 14, 10, 14)

    def tmx(self) -> str:
        out = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            f'<map version="1.10" orientation="orthogonal" renderorder="right-down" '
            f'width="{self.cols}" height="{self.rows}" '
            f'tilewidth="{T}" tileheight="{T}" infinite="0" '
            f'nextlayerid="{len(LAYERS) + 2}" nextobjectid="{len(self.objects) + 1}">',
            f' <tileset firstgid="1" name="placeholder" tilewidth="{T}" tileheight="{T}" '
            f'tilecount="{TILECOUNT}" columns="{TILECOUNT}">',
            f'  <image source="../tiles/placeholder.png" width="{TILECOUNT * T}" height="{T}"/>',
            " </tileset>",
        ]
        for i, name in enumerate(LAYERS, 1):
            csv = ",\n".join(",".join(map(str, row)) for row in self.grid[name])
            out += [
                f' <layer id="{i}" name="{name}" width="{self.cols}" height="{self.rows}">',
                '  <data encoding="csv">',
                csv,
                "</data>",
                " </layer>",
            ]
        out.append(f' <objectgroup id="{len(LAYERS) + 1}" name="objects">')
        for i, (obj_type, x, y, w, h, props) in enumerate(self.objects, 1):
            attrs = f'id="{i}" type="{obj_type}" x="{x}" y="{y}" width="{w}" height="{h}"'
            if props:
                ps = "".join(f'<property name="{k}" value="{v}"/>' for k, v in props.items())
                out.append(f"  <object {attrs}><properties>{ps}</properties></object>")
            else:
                out.append(f"  <object {attrs}/>")
        out += [" </objectgroup>", "</map>", ""]
        return "\n".join(out)


def test_map() -> MapBuilder:
    """Mapa de pruebas de las fases 2-4 (las pruebas dependen de estas posiciones)."""
    m = MapBuilder(60)
    m.ground(0, 16, 14)
    m.ground(20, 59, 14)
    m.fill("solid", 0, 0, 0, 13, STONE)
    m.fill("solid", 59, 0, 59, 13, STONE)
    m.fill("solid", 40, 11, 41, 13, STONE)
    m.fill("platforms", 8, 10, 12, 10, PLANK)
    m.fill("platforms", 13, 7, 16, 7, PLANK)
    m.fill("glitch_walls", 50, 8, 50, 13, GLITCH)
    m.fill("hazards", 30, 13, 32, 13, HAZARD)
    m.obj("player_spawn", 48, 200, 10, 14)
    m.obj("enemy", 160, 208, kind="slime", patrol_min=120, patrol_max=250)
    m.obj("pickup", 80, 196, kind="fragment", pickup_id="f1")
    m.obj("pickup", 224, 92, kind="fragment", pickup_id="f2")
    m.obj("checkpoint", 352, 208)
    m.obj("enemy", 416, 150, kind="bat")
    m.obj("enemy", 560, 208, kind="missing_guard", patrol_min=536, patrol_max=620)
    m.obj("pickup", 720, 196, kind="heart", pickup_id="h1")
    m.obj("pickup", 880, 196, kind="fragment", pickup_id="f3")
    m.obj("trigger", 752, 208, event="unlock_clip")
    return m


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


def notepad() -> MapBuilder:
    """Bloc de Notas (vertical, de abajo hacia arriba): párrafos, persecución del Cursor de
    texto, palabras tachadas (glitch) y la sala de la contraseña GUARDAR."""
    m = MapBuilder(30, 80)
    bottom = 79
    m.fill("solid", 0, 0, 0, bottom, TEXT)  # márgenes
    m.fill("solid", 29, 0, 29, bottom, TEXT)
    m.fill("solid", 0, 0, 29, 0, TEXT)
    m.fill("solid", 1, bottom, 28, bottom, TEXT)
    m.spawn(3, bottom)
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
    # 4. Sala final: golpear G-U-A-R-D-A-R en orden abre la salida
    m.fill("solid", 1, 18, 24, 18, TEXT)
    m.fill("platforms", 25, 18, 28, 18, TEXT)
    for order, (letter, col) in enumerate(zip("GUARDAR", (10, 16, 7, 22, 13, 19, 4))):
        m.tile_obj("letter_key", col, 17, letter=letter, order=order)
    m.tile_obj("sign", 26, 17, dialog_id="notepad_door")
    m.tile_obj("exit", 1, 14, 2, 4, target="desktop")
    m.fill("platforms", 24, 12, 27, 12, TEXT)
    m.pickup(26, 11, "fragment", "f3")
    return m


def offline() -> MapBuilder:
    """Sin Conexión: ~60 s de corredor con cactus y pterodáctilos, muro de cactus glitch y arena."""
    import random

    wall, arena = 491, 493
    m = MapBuilder(arena + 32)
    g = 14
    m.fill("solid", 0, g, m.cols - 1, g, DESERT)
    m.spawn(3, g)
    fragments = (100, 250, 400)
    rng = random.Random(7)  # diseño fijo: la misma semilla da siempre el mismo corredor
    col = 18
    while col < 462:
        if all(abs(col - f) > 4 for f in fragments) and abs(col - 240) > 3:
            if rng.random() < 0.25:  # pterodáctilo bajo (hay que saltar) o alto (no saltar)
                m.tile_obj("enemy", col, 13 if rng.random() < 0.5 else 11, kind="pterodactyl")
            else:
                for c in range(rng.choice((1, 1, 2))):
                    m.tile_obj("enemy", col + c, g - 1, kind="cactus")
        col += rng.randint(14, 22)
    for i, f in enumerate(fragments, 1):
        m.pickup(f, 11, "fragment", f"f{i}")
    m.tile_obj("checkpoint", 240, g - 1)
    m.tile_obj("checkpoint", 466, g - 1)
    m.tile_obj("trigger", 470, 0, 1, g, event="glitch_hint")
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


MAPS = {
    "test": test_map,
    "level1": level1,
    "level2": level2,
    "notepad": notepad,
    "offline": offline,
}


def main() -> None:
    for name, build in MAPS.items():
        (MAPS_DIR / f"{name}.tmx").write_text(build().tmx(), encoding="utf-8")
    print(f"{len(MAPS)} mapas generados en {MAPS_DIR}")


if __name__ == "__main__":
    main()
