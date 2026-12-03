import pygame


def draw(segments, size=(800, 600)):
    """Open a window, draw the segments, wait until it is closed."""
    pygame.init()
    screen = pygame.display.set_mode(size)
    pygame.display.set_caption("Turtle")
    screen.fill("white")
    cx, cy = size[0] / 2, size[1] / 2
    for (x1, y1), (x2, y2), color in segments:
        # turtle (0, 0) is the window center; pygame y points down, so flip y
        pygame.draw.line(screen, color, (cx + x1, cy - y1), (cx + x2, cy - y2), 2)
    pygame.display.flip()
    while pygame.event.wait().type != pygame.QUIT:
        pass
    pygame.quit()
