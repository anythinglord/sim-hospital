"""Fixed-step pygame view: the only loop that owns real time."""

import pygame

from sim_hospital.adapters.pygame_view import layout, renderer
from sim_hospital.adapters.pygame_view.input import Command, key_to_command
from sim_hospital.domain.world import World
from sim_hospital.pacing import SpeedController, TickAccumulator

FPS = 60
_SPEED_COMMANDS = frozenset(
    {Command.TOGGLE_PAUSE, Command.SET_X1, Command.SET_X2, Command.SET_X4}
)


def apply_command(
    command: Command, world: World, speed: SpeedController
) -> None:
    """Route a key command to the domain or the speed controller."""
    if command in _SPEED_COMMANDS:
        speed.apply(command)
    elif command is Command.ADMIT:
        world.hospital.admit(world.rng)
    elif command is Command.DISCHARGE:
        world.hospital.discharge()


def step_world(
    world: World,
    accumulator: TickAccumulator,
    speed: SpeedController,
    real_dt: float,
) -> int:
    """Advance the domain by the whole ticks this frame earned."""
    ticks = accumulator.advance(real_dt, speed.speed)
    for _ in range(ticks):
        world.step()
    return ticks


def main() -> int:
    pygame.init()
    screen = pygame.display.set_mode((layout.WIDTH, layout.HEIGHT))
    pygame.display.set_caption("Hospital Simulation")
    frame_clock = pygame.time.Clock()
    font = pygame.font.Font(None, 28)
    world = World.create()
    speed = SpeedController()
    accumulator = TickAccumulator()

    running = True
    while running:
        real_dt = frame_clock.tick(FPS) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            else:
                command = key_to_command(event)
                if command is not None:
                    apply_command(command, world, speed)
        step_world(world, accumulator, speed, real_dt)
        renderer.draw(screen, world, speed.speed, font)
        pygame.display.update()

    pygame.quit()
    return 0
