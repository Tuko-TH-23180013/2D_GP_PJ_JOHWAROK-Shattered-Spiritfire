"""플레이 HUD와 TAB이 공유하는 전투 스킬 설명/아이콘 등록부."""
from dataclasses import dataclass
from typing import Callable
import combat_skill_settings as cfg
import giant_skill_settings as giant


def giant_thrust_details():
    return (
        ('방망이를 굵은 도깨비 뿔로 바꿔 전방을 한 번 찌릅니다.', 'Transform the club into a heavy horn and thrust once.'),
        (f'피해 {giant.A_HIT.damage} · 재사용 {giant.A_COOLDOWN:g}초',f'Damage {giant.A_HIT.damage} / Cooldown {giant.A_COOLDOWN:g}s'),
        (f'전방 범위 {giant.A_HIT.reach:g} · 짧은 피격 경직 {giant.A_HIT.hitstun:g}초','Wide melee thrust / Brief hitstun'),
        ('A 한 번으로 발동 · 차징 없음 · 시전 방향 고정','Press A once / No charging / Direction locked'),
        ('시전 중 이동·점프·대시·전환 불가','No movement, new jumps, dash or form switch during cast'),
        ('공중 사용 가능 · 중력 유지 · 추가 무적 없음','Usable in air / Gravity continues / No extra invincibility'),
        ('벽 너머 피해 없음 · 별도 기절 없음','No damage through walls / No separate stun'),
    )


def giant_slam_details():
    return (
        ('짧게 전방 도약한 뒤 착지 지점을 강타합니다.','Leap forward and slam the landing area.'),
        (f'피해 {giant.S_HIT.damage} · 재사용 {giant.S_COOLDOWN:g}초',f'Damage {giant.S_HIT.damage} / Cooldown {giant.S_COOLDOWN:g}s'),
        (f'착지 양옆 각 {giant.S_HIT.reach:g} · 피격경직 {giant.S_HIT.hitstun:g}초','Local impact on both sides / Brief hitstun'),
        ('공중에서는 다시 뛰지 않고 전방 아래로 낙하','In air: descend forward without another jump'),
        ('첫 발판 착지 · 시전 후 최고점부터 수직 낙하 거리 계산','First platform / Fall distance from peak since cast'),
        (f'낙하100px마다 피해+{giant.S_FALL_BONUS_PER_100:.0%} · 최대+{giant.S_FALL_BONUS_CAP:.0%}',
         f'+{giant.S_FALL_BONUS_PER_100:.0%} damage per 100px fallen / Cap +{giant.S_FALL_BONUS_CAP:.0%}'),
        ('낙하 중 피해 없음 · 착지 순간 적마다 한 번','No falling contact damage / One hit per enemy on landing'),
        ('시전 방향 고정 · 점프/대시/전환 불가','Direction locked / No new jump, dash or form switch'),
        ('추가 무적·별도 기절 없음 · 취소 시 쿨타임 유지','No extra invincibility or stun / No cooldown refund'),
    )


def flurry_details():
    return (
        ('혼불 분신과 함께 전방을 빠르게 5회 난타합니다.',
         'Five rapid melee strikes with spirit doubles.'),
        (f'피해 {sum(h.damage for h in cfg.A_HITS)} · 재사용 {cfg.A_COOLDOWN:g}초',
         f'Damage {sum(h.damage for h in cfg.A_HITS)} / Cooldown {cfg.A_COOLDOWN:g}s'),
        (f'공격 범위 {cfg.A_HITS[0].reach:g}~{cfg.A_HITS[-1].reach:g} · 평타보다 짧은 경직',
         'Wide melee reach / Shorter hitstun than normal attacks'),
        ('A 한 번으로 고정 연타 · 추가 입력 불필요',
         'Press A once. No holding or repeated presses needed.'),
        ('Z로 중도 대시 취소 · 대시 횟수 필요',
         'Z cancels into a dash; requires a dash charge.'),
        ('취소하면 남은 타격 종료 · 쿨타임 반환 없음',
         'Cancel removes remaining hits; no cooldown refund.'),
        ('공중 사용 가능 · 사용 중에도 중력 적용',
         'Usable in air; gravity continues.'),
        ('지상에서는 제자리 · 사용 중 새 점프 불가',
         'Stationary on ground; no new jumps during flurry.'),
        ('피해는 장착 장비·거대화 보정에 따라 변합니다.',
         'Equipment and Enlarge modify damage.'),
    )


def rush_details():
    return (
        ('혼을 몸과 방망이에 두르고 짧게 돌진합니다.',
         'Gather souls around your body and club, then rush.'),
        (f'피해 {cfg.S_DAMAGE[0]}~{cfg.S_DAMAGE[1]} · 완충 {cfg.S_CHARGE_TIME:g}초',
         f'Damage {cfg.S_DAMAGE[0]}-{cfg.S_DAMAGE[1]} / Full charge {cfg.S_CHARGE_TIME:g}s'),
        (f'{cfg.S_MAX_CHARGES}회 저장 · {cfg.S_RECHARGE:g}초마다 1회 회복',
         f'{cfg.S_MAX_CHARGES} charges / One recovers every {cfg.S_RECHARGE:g}s'),
        ('S 짧게 누르고 놓기: 즉시 짧은 돌진',
         'Tap and release S for an immediate short rush.'),
        ('S 유지 후 놓기: 피해·공격 범위 증가',
         'Hold then release S for more damage and reach.'),
        (f'완충 명중: 일반 적 {cfg.S_FULL_CHARGE_STUN:g}초 기절 · 보스 제외',
         f'Full charge stuns normal enemies for {cfg.S_FULL_CHARGE_STUN:g}s; not bosses.'),
        ('차징 중 점프·방향 전환 가능 · 이동 속도 감소',
         'Jump and turn while charging; movement is slower.'),
        ('생존 중 피격 취소 없음 · 추가 무적 없음',
         'Surviving a hit keeps charge; no extra invincibility.'),
        ('공중 돌진 중에만 수평 유지 · 종료 후 중력 재개',
         'Only the rush suspends gravity; then gravity resumes.'),
        ('적 관통 / 적마다 1회 피해 · 벽 통과 불가',
         'Pierce enemies once each; cannot pass through walls.'),
        ('차징 시작에 1회 소모 · 취소 시 반환 없음',
         'Charge is spent at start; no refund on cancellation.'),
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
