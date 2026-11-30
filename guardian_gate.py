"""Wooden double door at the guardian's threshold."""
from math import cos, pi

from hahoe_precinct import OPEN_SECONDS


def draw(game, gate):
    from pico2d import pico2d as p

    center = (gate.left + gate.right) / 2
    size = 1.28
    def block(x1, y1, x2, y2, color):
        rect = game.camera.screen_rect(center+x1*size, gate.bottom+y1*size,
                                       center+x2*size, gate.bottom+y2*size)
        p.draw_rectangle(*rect, *color, filled=True)

    progress = min(1, game.gate_opening.age / OPEN_SECONDS)
    from tree_rope import draw as draw_rope
    approach = max(0, min(1, (game.player.x-center+430)/320))
    tension = approach*approach*(3-2*approach)
    draw_rope(game.visuals.tree_rope, game.camera,
              (center-410,gate.bottom+205), (center-48,gate.bottom+134),
              58-46*tension, 6)
    spread = cos(progress*progress*(3-2*progress)*pi/2)
    block(-46, 0, 46, 104, (15, 21, 28))
    block(-52, 0, 52, 4, (110, 110, 104))
    for side in (-1, 1):
        def panel(x1, y1, x2, y2, color):
            left = side*(43-x1*spread)
            right = side*(43-x2*spread)
            block(min(left,right), y1, max(left,right), y2, color)

        for plank in range(5):
            x = plank*8.6
            panel(x, 4, x+8.6, 100, (55+plank%3*7, 46+plank%3*5, 43))
            panel(x+1, 8, x+2, 96-plank*2, (93, 73, 57))
        for y in (18, 78):
            panel(0,y,42,y+6,(42,47,48))
            for x in (4,20,36):
                panel(x,y+2,x+2,y+4,(156,128,84))
        # The two halves of the guardian face separate with the leaves.
        panel(19,58,40,63,(115,88,60))
        panel(26,56,37,59,(169,149,99))
        panel(36,43,42,57,(108,81,56))
        panel(26,34,42,38,(32,29,31))
        panel(28,32,32,36,(169,144,101))
        pillar = side*47
        block(pillar-4,4,pillar+4,104,(72,63,56))
    block(-53,100,53,107,(85,72,61))
    block(-56,106,56,110,(125,108,84))
