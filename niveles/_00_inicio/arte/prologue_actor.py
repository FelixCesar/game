"""Actor de primer término con apoyos, profundidad y desintegración propios."""
import math
import pygame


class PrologueActor:
    NAMES = ('idle', 'startled', 'grip', 'slip', 'horizontal', 'release')
    SOURCES = tuple(f'art/cinematicas/actor_{name}_v2.png' for name in NAMES)
    CONTACT = (222, 229)
    GRIP_ANCHOR = (.81, .45)
    EMPTY_AT = 11.3

    def __init__(self, assets):
        self.frames = {}
        self.references = {}
        self.cache = {}
        for name, path in zip(self.NAMES, self.SOURCES):
            image = assets.image(path)
            bounds = image.get_bounding_rect(min_alpha=200)
            frame = image.subsurface(bounds) if bounds else image
            self.frames[name] = frame
            self.references[name] = max(1, frame.get_height() if name in self.NAMES[:4] else max(frame.get_size()))

    @staticmethod
    def pose_index(time):
        if time >= PrologueActor.EMPTY_AT:
            return None
        if time < 8:
            return 0
        for end, index in ((8.9,1),(9.5,2),(10.1,3),(10.7,4),(11.3,5)):
            if time < end:
                return index

    @staticmethod
    def smooth(value):
        value = max(0, min(1, value))
        return value*value*(3-2*value)

    def draw(self, surface, time, reduced, screen):
        index = self.pose_index(time)
        if index is None:
            return
        scale = surface.get_width()/480
        name = 'idle' if time < 2 else ('startled','grip','slip','horizontal','release','stream')[index]
        rect = None
        if name != 'stream':
            frame = self.frames[name]
            progress = self.smooth((time-8.9)/(self.EMPTY_AT-8.9))
            length = 380
            feet = pygame.Vector2(120, 400)
            if name == 'startled':
                recoil = self.smooth((time-6.5)/.24) if not reduced else 1
                feet += pygame.Vector2(-7,-8)*recoil
            elif name == 'slip':
                length = 320
                feet = pygame.Vector2(165,360).lerp((180,320), self.smooth((time-8.9)/.6) if not reduced else 0)
            elif name in ('horizontal','release'):
                length = 310-170*progress
                feet = pygame.Vector2(210,220).lerp((265,155),progress)
            if reduced and index >= 3:
                length, feet = 200, pygame.Vector2(245,175)
            factor = length*scale/self.references[name]
            key = name, round(length*scale)
            if key not in self.cache:
                if len(self.cache) >= 16:
                    self.cache.clear()
                self.cache[key] = pygame.transform.scale(frame, (max(1,round(frame.get_width()*factor)),
                                                                 max(1,round(frame.get_height()*factor))))
            image = self.cache[key]
            if name == 'grip':
                # La mano permanece apoyada mientras el torso resiste alrededor de ella.
                anchor = pygame.Vector2(image.get_width()*self.GRIP_ANCHOR[0], image.get_height()*self.GRIP_ANCHOR[1])
                angle = 0 if reduced else math.sin((time-8)*22)*.7
                origin = pygame.Vector2(self.CONTACT)*scale-anchor
                visible = surface.get_rect().move(-round(origin.x),-round(origin.y)).inflate(round(24*scale),round(24*scale))
                visible = visible.clip(image.get_rect())
                if visible:
                    image = image.subsurface(visible)
                    anchor -= visible.topleft
                center = pygame.Vector2(image.get_width()/2,image.get_height()/2)
                if angle:
                    image = pygame.transform.rotate(image,angle)
                    anchor = pygame.Vector2(image.get_width()/2,image.get_height()/2)+(anchor-center).rotate(-angle)
                rect = image.get_rect(topleft=(round(self.CONTACT[0]*scale-anchor.x),round(self.CONTACT[1]*scale-anchor.y)))
                shadow = pygame.Surface((round(20*scale),max(1,round(3*scale))),pygame.SRCALPHA)
                pygame.draw.ellipse(shadow,(3,8,16,110),shadow.get_rect())
                surface.blit(shadow,(round((self.CONTACT[0]-8)*scale),round((self.CONTACT[1]+1)*scale)))
            else:
                breathe = math.sin(time*2.4)*.6 if name == 'idle' and not reduced else 0
                rect = image.get_rect(topleft=(round(feet.x*scale-image.get_width()*.35),
                                               round((feet.y+breathe)*scale-image.get_height())))
            if name in ('horizontal','release'):
                center_y = screen.centery+(45 if name == 'horizontal' else 15)
                rect.midright = round((screen.right-8)*scale),round(center_y*scale)
            emitter = None
            if name == 'release':
                image = image.copy()
                erased = round(image.get_width()*(.15+.55*self.smooth((time-10.1)/.6)))
                band = max(1,round(3*scale))
                for y in range(0,image.get_height(),band):
                    edge = max(0,min(image.get_width(),erased+((y//band*17)%7-3)*round(2*scale)))
                    image.fill((0,0,0,0),(0,y,edge,band))
                emitter = pygame.Vector2((rect.left+erased)/scale,rect.centery/scale)
            previous_clip = surface.get_clip()
            if name == 'release':
                surface.set_clip(pygame.Rect(*(round(value*scale) for value in screen)))
            surface.blit(image,rect)
            surface.set_clip(previous_clip)
        if time >= 8.9:
            origin = pygame.Vector2(screen.left+12,screen.centery+20) if rect is None else emitter if emitter is not None else pygame.Vector2(rect.left/scale+8,rect.centery/scale)
            target = pygame.Vector2(screen.center)
            phase = 0 if reduced else time*1.9
            previous_clip = surface.get_clip()
            if name in ('release','stream'):
                surface.set_clip(pygame.Rect(*(round(value*scale) for value in screen)))
            for number in range(36):
                fraction = (number/36+phase)%1
                position = origin.lerp(target,fraction)
                position.y += (number%7-3)*(1-fraction)*3
                side = max(1,round((1+number%3)*scale))
                color = ('#63ECED','#F352BD','#FFF1CC')[number%3]
                surface.fill(color,(round(position.x*scale),round(position.y*scale),side,side))
            surface.set_clip(previous_clip)
        return rect
