"""공통 전투 스킬 아이콘 그리기. 게임 상태를 변경하지 않는다."""


def draw(hud,info,x,y,size):
    if info is None:
        hud.asset('skill_locked',x,y,size,size)
        return
    image=hud.images[info.icon]
    width=image.w//info.icon_columns
    image.clip_draw(info.icon_index*width,0,width,image.h,x,y,size,size)
