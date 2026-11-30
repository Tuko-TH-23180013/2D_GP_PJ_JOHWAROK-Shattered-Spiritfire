"""감투 비전록. 옥석과 영구 수련만 저장한다."""
import json
from pathlib import Path
import os
import tempfile

import sdl2
from reward_chest_ui import inside

DESK_X = 1235
TECHNIQUES = {
    'basic': ('잔불 수련', '기본 방망이', '귀무 난타 마지막 타격 피해 +25%', 15),
    'giant': ('돌뿔 수련', '거대 방망이', '귀왕 파쇄 준비 시간 20% 단축', 20),
}
ART = Path(__file__).parent / "docs/concepts/gamtu-training-ledger.png"
ROWS = ((115,398,867,531),(115,239,867,378))
ACTION = (601,86,863,159)
CLOSE = (1170,659,1260,699)
GOLD = (247,202,116)
JADE = (157,228,197)


class Chronicle:
    def __init__(self,path=None):
        self.path = Path(path) if path else None
        self.learned = set()
        self.enabled = set()
        self.milestones = set()
        self.selected = next(iter(TECHNIQUES))
        self.stamp_age = 1.0
        self.jade = 0
        if self.path and self.path.exists():
            record = json.loads(self.path.read_text(encoding='utf8'))
            self.jade = max(0,int(record['jade']))
            self.learned = set(record['learned'])
            self.enabled = set(record['enabled']) & self.learned
            self.milestones = set(record['milestones'])

    def save(self,jade):
        if self.path:
            self.path.parent.mkdir(parents=True,exist_ok=True)
            with tempfile.NamedTemporaryFile(mode='w',encoding='utf8',dir=self.path.parent,delete=False) as out:
                json.dump(dict(jade=jade,learned=sorted(self.learned),enabled=sorted(self.enabled),
                               milestones=sorted(self.milestones)),out)
            os.replace(out.name,self.path)
        self.jade = jade

    def update_menu(self,game):
        if sdl2.SDLK_ESCAPE in game.inputs.pressed or sdl2.SDLK_f in game.inputs.pressed:
            game.archive_open=False
            return
        for point in game.inputs.clicks:
            if inside(point,CLOSE):
                game.archive_open=False
                return
            for form,rect in zip(TECHNIQUES,ROWS):
                if inside(point,rect):
                    self.selected=form
                    game.archive_message=''
                    return
            if not inside(point,ACTION):
                continue
            form=self.selected
            if form in self.learned:
                self.enabled.symmetric_difference_update({form})
            else:
                price=TECHNIQUES[form][3]
                if game.rewards.jade < price:
                    game.archive_message='옥석이 부족합니다'
                    return
                self.learned.add(form)
                self.enabled.add(form)
                game.rewards.jade-=price
                self.stamp_age=0.
            self.save(game.rewards.jade)
            game.archive_message=''
            return


def training_status(game,form):
    if form not in TECHNIQUES:
        return '등록된 영구 수련 없음'
    state = '활성' if form in game.chronicle.enabled else '해제' if form in game.chronicle.learned else '미해금'
    return f'{TECHNIQUES[form][0]} · {state}'


def draw(game):
    from pico2d import pico2d as p
    from equipment_ui import frame
    hud=game.visuals.hud
    book=game.chronicle
    if not hasattr(game.visuals,'ledger_art'):
        game.visuals.ledger_art=p.load_image(str(ART))
    art=game.visuals.ledger_art
    art.draw(640,360,1280,720)

    def silk(left,bottom,right,top):
        # Sample unprinted silk from the approved ledger so dynamic fields share its grain.
        art.clip_draw(412,art.h-609,117,40,(left+right)/2,(bottom+top)/2,right-left,top-bottom)

    def emblem(form,x,y,size):
        sx,sy=(593,279) if form=='basic' else (603,465)
        art.clip_draw(sx,art.h-sy-101,101,101,x,y,size,size)

    silk(758,570,866,609)
    hud.text(811,588,f'옥석 {game.rewards.jade}',centered=True,font=hud.title,color=JADE)
    frame(CLOSE)
    hud.text(1215,678,'닫기',centered=True)
    for form,rect in zip(TECHNIQUES,ROWS):
        _,bottom,_,top=rect
        y=(bottom+top)/2
        silk(406,bottom,871,top)
        selected=form==book.selected
        frame((434,y-42,518,y+42),GOLD if selected else (113,104,95))
        emblem(form,476,y,72)
        hud.text(545,y+14,TECHNIQUES[form][0],font=hud.title,color=GOLD if selected else (217,203,190))
        status='활성' if form in book.enabled else '비활성' if form in book.learned else '미해금'
        hud.text(545,y-18,status+'  ·  '+('편성 중' if form in game.gear.equipped_forms else '미편성'),font=hud.small)
        if form in book.learned:
            size=22+round(9*max(0,1-book.stamp_age/.28)) if selected else 22
            frame((814-size,y-size,814+size,y+size),(232,136,109),(111,45,44))
            hud.text(814,y,'기록',centered=True,font=hud.small)
    form=book.selected
    name,_,effect,price=TECHNIQUES[form]
    silk(78,65,883,207)
    emblem(form,155,140,83)
    hud.text(225,164,name,font=hud.title,color=GOLD)
    hud.text(225,121,effect)
    frame(ACTION,JADE if form in book.learned or game.rewards.jade>=price else (138,123,108))
    action=('활성 해제' if form in book.enabled else '활성화') if form in book.learned else f'옥석 {price} · 해금'
    hud.text(732,122,action,centered=True,color=JADE)
    progress='   ·   '.join(label+' '+('완료' if key in book.milestones else '미달성') for key,label in (('mid','중간보스'),('main','지역 정화')))
    hud.text(225,83,game.archive_message or progress,font=hud.small)
