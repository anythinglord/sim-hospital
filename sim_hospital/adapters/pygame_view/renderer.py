"""Draw the live world; never mutate it."""

from typing import TYPE_CHECKING

import pygame

from sim_hospital.adapters.pygame_view import layout
from sim_hospital.pacing import Speed

if TYPE_CHECKING:
    from sim_hospital.domain.world import World

_HUD_FONT: pygame.font.Font | None = None


def _font() -> pygame.font.Font:
    global _HUD_FONT
    if _HUD_FONT is None:
        _HUD_FONT = pygame.font.Font(None, 28)
    return _HUD_FONT


def draw(
    surface: pygame.Surface,
    world: "World",
    speed: Speed = Speed.X1,
    font: pygame.font.Font | None = None,
) -> None:
    """Render walls, patients and the HUD from a read-only ``World``."""
    surface.fill(layout.BACKGROUND)
    for wall in layout.WALLS:
        pygame.draw.rect(surface, layout.WALL, wall)
    for index in range(world.hospital.waiting_count):
        pygame.draw.circle(
            surface, layout.PATIENT, layout.slot_for(index), layout.RADIUS
        )
    hud = f"{world.clock.stamp()}  {speed.label}"
    surface.blit(
        (font or _font()).render(hud, True, layout.TEXT),
        (layout.WALL_THICKNESS + 10, layout.WALL_THICKNESS + 10),
    )
