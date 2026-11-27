"""Ocho poses del autómata de archivo, compartidas por combate y montaje."""
import pygame


class IndexadorArt:
    SOURCE = 'art/explorador/indexador_v1.png'

    def __init__(self, assets):
        source = assets.image(self.SOURCE)
        w, h = source.get_size()
        self.frames = []
        self.cache = {}
        for i in range(8):
            x, y = round(i % 4 * w / 4), round(i // 4 * h / 2)
            cell = source.subsurface((x, y, round((i % 4 + 1) * w / 4)-x,
                                      round((i // 4 + 1) * h / 2)-y))
            bounds = cell.get_bounding_rect(min_alpha=180)
            self.frames.append(cell.subsurface(bounds))

    def pose(self, surface, index, feet, height, facing=-1):
        key = (index, round(height), facing)
        if key not in self.cache:
            if len(self.cache) > 48:
                self.cache.clear()
            source = self.frames[index]
            size = (max(1, round(source.get_width()*height/source.get_height())), max(1, round(height)))
            image = pygame.transform.scale(source, size)
            self.cache[key] = pygame.transform.flip(image, facing > 0, False)
        image = self.cache[key]
        surface.blit(image, image.get_rect(midbottom=(round(feet[0]), round(feet[1]))))

    def draw(self, surface, boss, offset, scale, reduced):
        index = {'idle':1, 'warn':4, 'charge':2 + int(boss.elapsed*9)%2,
                 'exposed':5, 'recover':0, 'dead':7}[boss.state]
        if boss.flash.active:
            index = 6
        if reduced and boss.state == 'charge':
            index = 4
        self.pose(surface, index, ((boss.rect.centerx-offset[0])*scale,
                                  (boss.rect.bottom-offset[1])*scale), 60*scale, boss.facing)
        if boss.state == 'warn':
            x = (boss.target_x-offset[0])*scale
            y = (boss.rect.bottom-offset[1])*scale
            pygame.draw.line(surface, '#FFCA84', (x-16*scale,y), (x+16*scale,y), max(1,round(3*scale)))
