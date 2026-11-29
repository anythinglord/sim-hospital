"""Translate pygame key presses into view commands."""

import pygame

from sim_hospital.pacing import Command

_KEYS = {
    pygame.K_a: Command.ADMIT,
    pygame.K_d: Command.DISCHARGE,
    pygame.K_p: Command.TOGGLE_PAUSE,
    pygame.K_1: Command.SET_X1,
    pygame.K_2: Command.SET_X2,
    pygame.K_4: Command.SET_X4,
}


def key_to_command(event: pygame.event.Event) -> Command | None:
    """Return the command bound to a key press, or ``None`` for any other event."""
    if event.type != pygame.KEYDOWN:
        return None
    return _KEYS.get(event.key)
