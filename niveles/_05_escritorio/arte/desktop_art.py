"""Iconos detallados dentro de las plataformas originales del escritorio."""
from niveles._05_escritorio import config as cfg

import logging

import pygame

import settings as s
from general.meta.windows_icons import installed_icons

TASKBAR_ICON = 10


class DesktopArt:
    def __init__(self, assets):
        self.assets = assets
        sheet = assets.image('art/escritorio/iconos_fuente_v1.png')
        names = ('notepad', 'recycle_bin', 'word', 'excel', 'spotify', 'whatsapp', 'chrome')
        self.scaled = {}
        self.native = dict(installed_icons())
        self.labels = {}  # (texto, color, escala) -> etiqueta ya ampliada
        if sheet.get_size() != (2172, 724):
            logging.getLogger(__name__).warning('Iconos detallados incompatibles; se usa el respaldo')
            self.icons = {name: assets.image(f'ui/icon_{name}.png') for name in names}
        else:
            self.icons = {}
            for index, name in enumerate(names):
                left, right = index * 2172 // 7, (index + 1) * 2172 // 7
                cell = sheet.subsurface((left, 190, right - left, 340))
                self.icons[name] = cell.subsurface(cell.get_bounding_rect(min_alpha=128))
        self.icons.update({name: image for name, image in self.native.items() if name in names})
        for name in ('spotify', 'whatsapp', 'firefox'):
            image = assets.image(f'art/escritorio/{name}_original.png')
            if min(image.get_size()) > 16:
                bounds = image.get_bounding_rect(min_alpha=1)
                self.icons[name] = image.subsurface(bounds)
                self.native[name] = self.icons[name]
        if 'firefox' not in self.icons:
            self.icons['firefox'] = self.icons['chrome']
        for name in ('explorer', 'youtube', 'root'):
            image = pygame.Surface((64, 64), pygame.SRCALPHA)
            if name == 'explorer':
                pygame.draw.rect(image, '#D89E37', (5, 12, 27, 15), border_radius=3)
                pygame.draw.rect(image, '#FFD777', (3, 23, 58, 35), border_radius=5)
                pygame.draw.rect(image, '#FFF0AC', (7, 27, 50, 5), border_radius=2)
            elif name == 'youtube':
                pygame.draw.rect(image, '#F13B4B', (2, 12, 60, 41), border_radius=10)
                pygame.draw.polygon(image, 'white', ((26, 22), (26, 44), (45, 33)))
            else:
                pygame.draw.rect(image, '#8DAAC6', (4, 17, 56, 39), border_radius=5)
                pygame.draw.rect(image, '#D1E4F0', (8, 21, 48, 18), border_radius=3)
                pygame.draw.circle(image, '#78E4C4', (49, 48), 3)
            self.icons[name] = self.native.get(name, image)
        # versiones pequeñas para la barra de tareas, calculadas una sola vez
        self.taskbar = {name: self._resize(name, (TASKBAR_ICON, TASKBAR_ICON))
                        for name in ('notepad', 'word', 'chrome')}

    def _resize(self, name, size):
        """Los íconos reales se suavizan al reducirlos; el pixel art se escala sin suavizado."""
        resize = pygame.transform.smoothscale if name in self.native else pygame.transform.scale
        return resize(self.icons[name], size)

    def draw(self, surface, icon, locked, scale, *, completed=False):
        rect = pygame.Rect(*(round(value * scale) for value in icon.rect))
        key = icon.key, rect.size
        if key not in self.scaled:
            self.scaled[key] = self._resize(icon.key, rect.size)
        surface.blit(self.scaled[key], rect)
        protected = rect.copy()
        pygame.draw.line(surface, '#D7F5F4' if icon.target and not locked else '#62798C',
                         rect.topleft, (rect.right - 1, rect.top), max(1, round(scale / 2)))
        if locked or not icon.target:
            badge = pygame.Rect(rect.right - round(6 * scale), rect.bottom - round(6 * scale),
                                round(6 * scale), round(6 * scale))
            surface.fill('#172B45', badge)
            shackle = badge.inflate(-round(2 * scale), -round(scale))
            pygame.draw.rect(surface, '#FFE08A', shackle, max(1, round(scale / 2)))
            surface.fill('#FFE08A', (badge.x + scale, badge.centery, 4 * scale, 3 * scale))
        elif completed:
            x,y=rect.right-round(6*scale),rect.bottom-round(6*scale)
            pygame.draw.lines(surface,'#87E7C7',False,
                              ((x,y+round(3*scale)),(x+round(2*scale),y+round(5*scale)),
                               (x+round(6*scale),y)),max(1,round(scale)))
        font = self.assets.font(None, 10)
        lines = (icon.label, 'Bloqueado' if locked else 'Próximamente' if not icon.target else 'Completado' if completed else 'W: abrir')
        y = rect.bottom + round(2 * scale)
        for index, text in enumerate(lines):
            color = '#FFFFFF' if index == 0 else '#87E7C7' if completed and not locked else '#FFE08A'
            label = self.labels.get((text, color, scale))
            if label is None:
                label = font.render(text, False, color)
                label = pygame.transform.scale(label, (max(1, round(label.get_width() * scale)),
                                                      max(1, round(label.get_height() * scale))))
                self.labels[(text, color, scale)] = label
            box = label.get_rect(midtop=(rect.centerx, y)).inflate(round(4 * scale), round(2 * scale))
            if box.bottom > surface.get_height() - round(cfg.BARRA_TAREAS_ALTO * scale):
                box.midright = (rect.left - round(2 * scale), rect.centery)
            surface.fill('#172B45', box)
            surface.blit(label, label.get_rect(center=box.center))
            y = box.bottom + round(scale)
            protected.union_ip(box)
        return protected
