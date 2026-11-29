"""능력·무기·폼 초상화 데모 아틀라스. 기존 의미 이름을 여러 UI에서 공유한다."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Tile:
    atlas: str
    column: int
    row: int
    columns: int
    rows: int
    bounds: tuple | None = None


TILES = {
    'portrait_basic': Tile('form_portraits_demo',0,0,2,1),
    'portrait_giant': Tile('form_portraits_demo',1,0,2,1),
    'skill_slash': Tile('ability_weapon_demo',0,0,2,2,(4,4,623,598)),
    'skill_spirit': Tile('ability_weapon_demo',1,0,2,2,(632,4,1250,598)),
    'weapon_basic': Tile('ability_weapon_demo',0,1,2,2,(4,605,623,1213)),
    'weapon_heavy': Tile('ability_weapon_demo',1,1,2,2,(632,605,1250,1213)),
}


def draw(hud,name,x,y,w,h):
    tile=TILES.get(name)
    if tile is None:
        return False
    image=hud.images[tile.atlas]
    # 좌상단 기준 그리드를 Pico2D의 좌하단 원점으로 변환한다.
    left=tile.column*image.w//tile.columns
    right=(tile.column+1)*image.w//tile.columns
    top=tile.row*image.h//tile.rows
    bottom=(tile.row+1)*image.h//tile.rows
    if tile.bounds:
        left,top,right,bottom=tile.bounds
    image.clip_draw(left,image.h-bottom,right-left,bottom-top,
                    round(x),round(y),round(w),round(h))
    return True
