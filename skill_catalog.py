"""플레이 HUD와 TAB이 공유하는 전투 스킬 설명/아이콘 등록부."""
from dataclasses import dataclass
from typing import Callable
import combat_skill_settings as cfg
import giant_skill_settings as giant


def giant_thrust_details():
    return (
        ('방망이를 굵은 뿔로 바꿔 강하게 찌릅니다.', 'Turn the club into a heavy horn and thrust.'),
        ('A를 한 번 누르면 발동합니다.', 'Press A once to attack.'),
        ('공중에서도 사용하며, 공격 방향은 고정됩니다.', 'Usable in air; attack direction is fixed.'),
        ('공격 중에는 이동하거나 대시할 수 없습니다.', 'Cannot move or dash during the attack.'),
        (f'재사용 {giant.A_COOLDOWN:g}초', f'Cooldown {giant.A_COOLDOWN:g}s'),
    )


def giant_slam_details():
    return (
        ('땅에서는 앞으로 뛰어올라 주변을 내려찍습니다.', 'Leap forward and slam the ground around you.'),
        ('공중에서는 아래로 내려찍습니다.', 'In air, plunge down to the ground.'),
        (f'높이에서 떨어질수록 강해집니다. 최대 {1+giant.S_FALL_BONUS_CAP:g}배!',
         f'A longer fall deals more damage, up to {1+giant.S_FALL_BONUS_CAP:g}x!'),
        ('처음 닿는 발판에 착지합니다.', 'Land on the first platform you reach.'),
        ('공격 중 방향 변경과 대시는 할 수 없습니다.', 'Cannot turn or dash during the attack.'),
        (f'재사용 {giant.S_COOLDOWN:g}초', f'Cooldown {giant.S_COOLDOWN:g}s'),
    )


def flurry_details():
    return (
        (f'혼불 분신과 함께 앞의 적을 {len(cfg.A_HITS)}번 때립니다.',
         f'Strike enemies ahead {len(cfg.A_HITS)} times with spirit doubles.'),
        ('A를 한 번 누르면 빠르게 연속 공격합니다.', 'Press A once for a rapid flurry.'),
        ('대시 횟수가 있으면 Z로 끊고 대시합니다.', 'With a dash charge, press Z to cancel into a dash.'),
        ('공중에서도 사용할 수 있습니다.', 'Can also be used in air.'),
        (f'재사용 {cfg.A_COOLDOWN:g}초', f'Cooldown {cfg.A_COOLDOWN:g}s'),
    )


def rush_details():
    return (
        ('S를 짧게 눌렀다 놓으면 빠르게 돌진합니다.', 'Tap and release S to rush forward.'),
        ('길게 모을수록 더 강하고 넓게 공격합니다.', 'Hold longer for a stronger, wider attack.'),
        (f'최대로 모으면 일반 적을 {cfg.S_FULL_CHARGE_STUN:g}초 기절시킵니다.',
         f'Full charge stuns normal enemies for {cfg.S_FULL_CHARGE_STUN:g}s.'),
        ('완충 명중 시 보스 평타의 후속타를 끊습니다.', 'Full charge breaks a boss basic follow-up.'),
        ('모으는 동안 느리게 이동하며 점프할 수 있습니다.', 'Move slowly and jump while charging.'),
        ('적은 뚫고 지나가지만 벽은 통과하지 못합니다.', 'Rush through enemies, but not walls.'),
        (f'최대 {cfg.S_MAX_CHARGES}회 저장 · {cfg.S_RECHARGE:g}초마다 1회 회복',
         f'Up to {cfg.S_MAX_CHARGES} charges / Recover one every {cfg.S_RECHARGE:g}s'),
    )


@dataclass(frozen=True)
class SkillInfo:
    key: str
    name: str
    english: str
    icon: str
    icon_index: int
    cooldown_attr: str
    details: Callable[[], tuple[tuple[str,str], ...]]
    charges_attr: str | None = None
    max_charges: Callable[[], int] | None = None
    charge_kind: str | None = None
    icon_columns: int = 2
    cooldown_seconds: Callable[[], float] = lambda: 0.


SKILLS = {
    ('giant','S'): SkillInfo('S','혼산 붕괴','Soul Mountain','giant_skills_demo',1,
                            'giant_s_cooldown',giant_slam_details,cooldown_seconds=lambda:giant.S_COOLDOWN),
    ('giant','A'): SkillInfo('A','귀왕 파쇄','Horn Breaker','giant_skills_demo',0,
                            'giant_a_cooldown',giant_thrust_details,cooldown_seconds=lambda:giant.A_COOLDOWN),
    ('basic','A'): SkillInfo('A','귀무난타','Ghost Flurry','basic_skills_demo',0,
                            'a_cooldown',flurry_details,cooldown_seconds=lambda:cfg.A_COOLDOWN),
    ('basic','S'): SkillInfo('S','혼불 폭쇄','Soul Rush','basic_skills_demo',1,
                            's_recharge',rush_details,'s_charges',lambda:cfg.S_MAX_CHARGES,'charge',
                            cooldown_seconds=lambda:cfg.S_RECHARGE),
}


def get_skill(weapon,key):
    return SKILLS.get((weapon,key))


def state(player,info):
    remaining=getattr(player.skills,info.cooldown_attr)
    charges=getattr(player.skills,info.charges_attr) if info.charges_attr else None
    progress=player.skills.charge_ratio if info.charge_kind and player.skills.kind==info.charge_kind else None
    return remaining,charges,progress
