"""Pygame-free geometry for the hospital view."""

WIDTH, HEIGHT = 800, 600
WALL_THICKNESS = 10
RADIUS = 10
COLUMNS = 8
FIRST_X, FIRST_Y = 60, 100
COLUMN_GAP, ROW_GAP = 100, 100

BACKGROUND = (255, 255, 255)
PATIENT = (255, 0, 0)
WALL = (1, 29, 105)
TEXT = (0, 0, 0)

WALLS = (
    (0, 0, WIDTH, WALL_THICKNESS),
    (0, HEIGHT - WALL_THICKNESS, WIDTH, WALL_THICKNESS),
    (0, 0, WALL_THICKNESS, HEIGHT),
    (WIDTH - WALL_THICKNESS, 0, WALL_THICKNESS, HEIGHT),
)


def slot_for(index: int) -> tuple[int, int]:
    """Return the centre of the slot for a patient's admission index."""
    row, column = divmod(index, COLUMNS)
    return FIRST_X + column * COLUMN_GAP, FIRST_Y + row * ROW_GAP
