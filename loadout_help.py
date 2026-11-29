"""플레이어가 장비창에서 읽는 짧은 설명. 전투 설정은 여기서 변경하지 않는다."""
import growth_settings as cfg


def describe(action):
    return {
        'form:basic': ('기본 방망이','Basic club','weapon_basic',(
            ('빠른 3연타로 적을 몰아붙입니다.','Pressure enemies with a fast three-hit combo.'),
            ('짧은 틈에 공격하고 빠르게 빠져나오기 좋습니다.','Good for quick attacks and retreats.'),
            ('A: 혼불 분신 연타 · S: 힘을 모아 돌진','A: Spirit flurry / S: Charged rush'),
        )),
        'form:giant': ('거대 방망이','Giant club','weapon_heavy',(
            ('넓고 묵직한 2연타를 사용합니다.','Use a wide, heavy two-hit combo.'),
            ('공격은 느리지만 한 방이 강합니다.','Slower attacks with powerful blows.'),
            ('A: 강하게 찌르기 · S: 뛰어올라 내려찍기','A: Heavy thrust / S: Leaping slam'),
        )),
        'ability:enlarge': ('거대화','Enlarge','skill_slash',(
            (f'{cfg.GIANT_DURATION:g}초 동안 몸과 공격 범위가 커집니다.',f'Grow larger with wider attacks for {cfg.GIANT_DURATION:g}s.'),
            (f'주는 피해 +{cfg.GIANT_DAMAGE:.0%} · 받는 피해 -{cfg.GIANT_REDUCTION:.0%}',f'Damage +{cfg.GIANT_DAMAGE:.0%} / Damage taken -{cfg.GIANT_REDUCTION:.0%}'),
            ('이동과 대시가 느려지고, 적에게 맞기 쉬워집니다.','Move and dash slower; easier for enemies to hit.'),
            (f'재사용 {cfg.GIANT_COOLDOWN:g}초',f'Cooldown {cfg.GIANT_COOLDOWN:g}s'),
        )),
        'ability:blink': ('축지','Blink','skill_spirit',(
            ('방향키 방향으로 짧게 순간이동합니다.','Teleport a short distance in the arrow-key direction.'),
            ('방향키를 누르지 않으면 바라보는 쪽으로 갑니다.','Without an arrow key, teleport forward.'),
            ('벽은 통과하지 못하며, 무적 효과는 없습니다.','Cannot pass through walls; grants no invincibility.'),
            (f'재사용 {cfg.BLINK_COOLDOWN:g}초',f'Cooldown {cfg.BLINK_COOLDOWN:g}s'),
        )),
    }[action]
