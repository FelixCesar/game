"""Seis recorridos de campaña, con geometría y objetivos propios."""
import pygame

from general.world.tilemap import MapObject, Tilemap

COLS, ROWS, FLOOR = 180, 20, 18
T = 16
TITLES = {
    'missing': 'Mazmorra Missing', 'sandbox': 'Bastidores de Crown Quest',
    'explorer': 'Explorador de archivos', 'whatsapp': 'El Grupo Familiar',
    'youtube': 'YouTube / Pestañas', 'root': 'C: / La traición',
}
OBJECTIVES = {
    'missing': ('Libera el primer sello', 'Engaña al carcelero con tu eco', 'Cruza la cripta fracturada', 'Busca la puerta de servicio'),
    'sandbox': ('Calibra el salto', 'Estabiliza el puente', 'Cruza el pulso', 'Compila la salida'),
    'explorer': ('Documentos', 'Proyecto NULL', 'Crown Quest', 'System32'),
    'whatsapp': ('Lee el mensaje original', 'Verifica el remitente', 'Silencia el audio', 'Desactiva el reenvío'),
    'youtube': ('Activa la pestaña 1', 'Omite el anuncio', 'Encuentra la pestaña que suena', 'Detén la reproducción'),
    'root': ('Anula el permiso de lectura', 'Anula el permiso de escritura', 'Cancela el reinicio', 'Desconecta al Cursor'),
}
# Cada tramo cambia altura y distancia; los saltos no requieren mejoras de física.
LAYOUTS = {
    'explorer': ((17, 15, 8), (25, 12, 9), (52, 15, 9), (62, 12, 8), (92, 15, 9), (102, 12, 9), (132, 15, 9), (142, 12, 8)),
    'whatsapp': ((16, 15, 9), (26, 12, 8), (54, 15, 9), (64, 12, 8), (94, 15, 9), (104, 12, 8), (134, 15, 9), (144, 12, 8)),
    'youtube': ((17, 15, 6), (24, 12, 9), (54, 15, 6), (61, 12, 9), (94, 15, 6), (101, 12, 9), (134, 15, 6), (141, 12, 10)),
    'root': ((17, 15, 7), (25, 12, 9), (54, 15, 7), (62, 12, 8), (94, 15, 7), (102, 12, 9), (147, 15, 6)),
}


def campaign_map(level_id: str) -> Tilemap:
    if level_id in ('missing','sandbox'):
        from general.world.act1_maps import act1_map
        return act1_map(level_id)
    if level_id not in TITLES:
        raise ValueError(f'Nivel de campaña desconocido: {level_id}')
    layers = {name: [[None] * COLS for _ in range(ROWS)]
              for name in ('solid', 'platforms', 'glitch_walls', 'hazards')}
    for row in range(FLOOR, ROWS):
        layers['solid'][row] = [True] * COLS
    for row in range(FLOOR):
        layers['solid'][row][0] = layers['solid'][row][-1] = True
    for col, row, width in LAYOUTS[level_id]:
        for x in range(col, col + width):
            layers['platforms'][row][x] = True
    # Fosos de pinchos, con borde de suelo visible y rutas superiores alcanzables.
    for start in (21, 59, 99, 139):
        for col in range(start, start + 4):
            layers['hazards'][FLOOR - 1][col] = True
    objects = [MapObject('player_spawn', '', pygame.Rect(48, FLOOR*T-14, 10, 14))]
    for col in (43, 83, 123, 158):
        objects.append(MapObject('checkpoint', '', pygame.Rect(col*T, (FLOOR-1)*T, 16, 16)))
    if level_id in ('missing', 'sandbox'):
        for col in (38, 78, 118):
            for row in range(8, FLOOR):
                layers['glitch_walls'][row][col] = True
    for index, col in enumerate((30, 67, 107, 148)):
        if level_id == 'root' and index == 3:
            continue
        objects.append(MapObject('campaign_node', str(index), pygame.Rect(col*T, 11*T, 24, 16), {'index': index}))
        # Un sello físico después de cada prueba, fuera del alcance de un salto.
        for row in range(FLOOR):
            layers['solid'][row][(index+1)*40] = True
    enemies = ('bat', 'missing_guard') if level_id in ('missing', 'sandbox') else ('letter',)
    if level_id == 'root':
        enemies = ()
    for index, col in enumerate((13, 48, 88, 128, 154)):
        if enemies:
            objects.append(MapObject('enemy', '', pygame.Rect(col*T, (FLOOR-1)*T, 16, 16),
                           {'kind': enemies[index % len(enemies)], 'patrol_min': col*T-48, 'patrol_max': col*T+48}))
    for index, col in enumerate((32, 72, 112)):
        objects.append(MapObject('pickup', '', pygame.Rect(col*T, 10*T, 12, 12),
                                 {'kind': 'fragment', 'pickup_id': index}))
    objects.append(MapObject('exit', '', pygame.Rect(174*T, (FLOOR-3)*T, 32, 48),
                             {'target': {'missing': 'sandbox', 'sandbox': 'crash', 'root': 'credits'}.get(level_id, 'desktop')}))
    return Tilemap(COLS, ROWS, layers, objects)
