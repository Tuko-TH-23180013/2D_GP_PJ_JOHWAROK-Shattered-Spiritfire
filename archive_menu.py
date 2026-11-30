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
CARDS = ((270,245,620,435),(660,245,1010,435))
CLOSE = (935,480,1010,525)


class Chronicle:
    def __init__(self,path=None):
        self.path = Path(path) if path else None
        self.learned = set()
        self.enabled = set()
        self.milestones = set()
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
            for form,rect in zip(TECHNIQUES,CARDS):
                if not inside(point,rect):continue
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
                self.save(game.rewards.jade)
                game.archive_message=''
                return


def training_status(game,form):
    if form not in TECHNIQUES:
        return '등록된 영구 수련 없음'
    state = '활성' if form in game.chronicle.enabled else '해제' if form in game.chronicle.learned else '미해금'
    return f'{TECHNIQUES[form][0]} · {state}'


def draw(game):
    from equipment_ui import frame
    hud=game.visuals.hud
    book=game.chronicle
    frame((220,150,1060,555))
    hud.text(275,505,'감투 비전록',font=hud.title)
    hud.text(500,505,f'옥석 {game.rewards.jade}     수련 해금 {len(book.learned)} / {len(TECHNIQUES)}')
    frame(CLOSE)
    hud.text(972,503,'닫기',centered=True)
    for (form,(name,weapon,effect,price)),rect in zip(TECHNIQUES.items(),CARDS):
        frame(rect)
        x=(rect[0]+rect[2])/2
        hud.text(x,397,name,centered=True,font=hud.title)
        hud.text(x,356,weapon + (" · 편성 중" if form in game.gear.equipped_forms else " · 미편성"),centered=True)
        hud.text(x,320,effect,centered=True,font=hud.small)
        action=('사용 중 · 해제' if form in book.enabled else '장착') if form in book.learned else f'영구 해금 · 옥석 {price}'
        hud.text(x,270,action,centered=True)
    reached='  ·  '.join(label+' '+('완료' if key in book.milestones else '미달성') for key,label in (('mid','중간보스'),('main','지역 정화')))
    hud.text(640,195,game.archive_message or reached,centered=True)
