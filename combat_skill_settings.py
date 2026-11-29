"""기본 폼 스킬 데모 시험값. 최종 밸런스가 아니다."""
from attack import AttackData

A_COOLDOWN = 8.0
S_MAX_CHARGES = 2
S_RECHARGE = 8.0
S_TAP_WINDOW = .12
S_CHARGE_TIME = .60
S_CHARGE_MOVE = .40
S_DISTANCE = 150.0
S_DURATION = .16
S_RECOVERY = .12
S_DAMAGE = (8, 30)
S_REACH = (100, 165)
S_HEIGHT = (75, 120)
S_HITSTUN = .10
S_FULL_CHARGE_STUN = .45  # 일반 몬스터만. 보스 강인도/다운과 독립인 시험값.
A_HITS = tuple(AttackData('귀무난타', .10 if i == 0 else .025,
                         .05 if i < 4 else .08, .035 if i < 4 else .14,
                         5 if i < 4 else 10, 2, 125 if i < 4 else 145,
                         90 if i < 4 else 110, .055) for i in range(5))
