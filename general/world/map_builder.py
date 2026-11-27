"""Construcción compartida de mapas Tiled y mapa de pruebas."""
T = 16
GRASS, DIRT, STONE, GLITCH, HAZARD, PLANK, TEXT, STRUCK, DESERT = range(1, 10)
ROWS = 17
TILECOUNT = 9
LAYERS = ("background", "solid", "platforms", "glitch_walls", "hazards", "foreground")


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
