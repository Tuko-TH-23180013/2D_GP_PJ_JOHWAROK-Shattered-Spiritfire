"""Wooden double door at the guardian's threshold."""
from math import cos, pi

from hahoe_precinct import OPEN_SECONDS


def draw(game, gate):
    from pico2d import pico2d as p

    center = (gate.left + gate.right) / 2
    from pathlib import Path
    if not hasattr(game.visuals,'guardian_door'):
        asset=Path(__file__).resolve().parent/'Sprite_sheet/Environment/guardian_precinct/doors.png'
        game.visuals.guardian_door=p.load_image(str(asset))
    image=game.visuals.guardian_door
    height=194
    width=height*image.w/image.h
    p.draw_rectangle(*game.camera.screen_rect(center-width/2,gate.bottom,center+width/2,
                                               gate.bottom+height),18,22,26,filled=True)
    progress = min(1, game.gate_opening.age / OPEN_SECONDS)
    from tree_rope import draw as draw_rope
    approach = max(0, min(1, (game.player.x-center+430)/320))
    tension = approach*approach*(3-2*approach)
    draw_rope(game.visuals.tree_rope, game.camera,
              (center-410,gate.bottom+205), (center-48,gate.bottom+134),
              58-46*tension, 6)
    spread = cos(progress*progress*(3-2*progress)*pi/2)
    for leaf,side in enumerate((-1,1)):
        hinge=center+side*width/2
        leaf_width=max(2,width*.5*spread)
        x=hinge-side*leaf_width/2
        left,right=round(leaf*image.w/2),round((leaf+1)*image.w/2)
        image.clip_draw(left,0,right-left,image.h,*game.camera.screen_point(x,gate.bottom+height/2),
                        leaf_width*game.camera.zoom,height*game.camera.zoom)
