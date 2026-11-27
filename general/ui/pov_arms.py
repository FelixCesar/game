"""Brazos subjetivos de Pix con apoyos ocultos, compartidos por las cinemáticas."""
import settings as s

from math import sin

import pygame

from general.core.assets import Assets

ARM_HEIGHTS = s.PRIMERA_PERSONA_BRAZOS_BRAZO_ALTURAS
ARM_ROOTS = s.PRIMERA_PERSONA_BRAZOS_BRAZO_ORIGENES


class PovArms:
    SOURCES = ('art/cinematicas/pix_manos_pov_v1.png',
               'art/cinematicas/pix_brazo_izquierdo_pov_v2.png')

    def __init__(self, assets: Assets) -> None:
        source = assets.image(self.SOURCES[0])
        left = assets.image(self.SOURCES[1])
        right = source.subsurface((source.get_width() // 2, 0,
                                   source.get_width() // 2, source.get_height()))
        self.arms = tuple(image.subsurface(image.get_bounding_rect(min_alpha=200))
                          for image in (left, right))
        self.scaled = {}

    def draw(self, surface: pygame.Surface, gesture: float, time: float,
             reduced: bool, *, bottom: float, roots: tuple = ARM_ROOTS,
             angles: tuple | None = None) -> None:
        width, height = surface.get_size()
        size = surface.get_size()
        if size not in self.scaled:
            if len(self.scaled) >= 2:
                self.scaled.clear()
            self.scaled[size] = tuple(pygame.transform.scale(image, (
                round(image.get_width() * height * ratio / image.get_height()),
                round(height * ratio),
            )) for image, ratio in zip(self.arms, ARM_HEIGHTS))
        breathing = 0 if reduced else sin(time * 2) * .35
        if angles is None:
            angles = (-4 + 11 * gesture, -3 + 2 * gesture)
        angles = (angles[0] + breathing, angles[1])
        previous_clip = surface.get_clip()
        surface.set_clip(previous_clip.clip((0, 0, width, round(height * bottom))))
        for index, (image, angle, root) in enumerate(zip(self.scaled[size], angles, roots)):
            pivot = pygame.Vector2(image.get_width() * (.06 if index == 0 else 1),
                                   image.get_height())
            anchor = pygame.Vector2(width * root[0], height * root[1])
            # El apoyo permanece oculto al girar, sin desplazar el extremo cortado al plano.
            center = anchor + (pygame.Vector2(image.get_rect().center) - pivot).rotate(-angle)
            rotated = pygame.transform.rotate(image, angle)
            surface.blit(rotated, rotated.get_rect(center=(round(center.x), round(center.y))))
        surface.set_clip(previous_clip)
