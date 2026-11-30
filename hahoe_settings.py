"""중간보스 구체화 1차 시험값. 평타/표현 수치는 이후 스킬과 함께 조정."""
from attack import AttackData

BODY_WIDTH = 54
MAX_HP = 1500
STAGGER_LIMIT = 200
STAGGER_GROWTH_SECONDS = 20.0
STAGGER_TIME_GAIN = 15
STAGGER_DOWN_GAIN = 80
STAGGER_RESIST_SECONDS = 5.0
MASK_FALL_SECONDS = 1.2
BODY_RELEASE_SECONDS = 1.45
SPIRIT_FADE_SECONDS = 1.05
DEATH_SECONDS = MASK_FALL_SECONDS + BODY_RELEASE_SECONDS + SPIRIT_FADE_SECONDS
BODY_HEIGHT = 104  # 기본 주인공 64의 약 1.6배. 검/군모 깃/옷자락은 피격 제외.
DISPLAY_HEIGHT = 132  # 현재 주인공의 표시 높이 약82에 맞춘 외형 기준.
APPROACH_SPEED = 105
ENGAGE_DISTANCE = 105
COMBO_REST = .65
SECOND_STEP_SPEED = 110
COMBO = (
    AttackData('Hahoe cross cut', .50, .14, .24, 8, 0, 92, 68),
    AttackData('Hahoe downward cut', .38, .16, .55, 10, 0, 105, 82),
)

# 귀면 발도 시험값. 이동 거리와 예고 영역은 같은 공격 객체에서 계산한다.
DRAW_FIRST_DELAY = 8.0
DRAW_INTERVAL = 9.0  # 종료/다운 취소 후부터 다음 예약까지.
DRAW_DISTANCE = 300.0
DRAW_REST = .75
DRAW_HIT = AttackData('귀면 발도', .95, .36, .85, 24, 0, 100, 76)

# 반월 검무: 중심 좌우 범위, 낮은 높이로 점프 회피 허용. 수치는 시험값.
SWEEP_HIT = AttackData('반월 검무', .95, .24, .95, 26, 0, 180, 64)
SWEEP_BOTTOM = 8
SWEEP_REST = .8
SWEEP_WAVE_DISTANCE = 360
SWEEP_WAVE_SPEED = 420
SWEEP_WAVE_WIDTH = 24

# 혼기 축적/폭주: 조정 가능한 시험값. 이전 공격 전체 종료 후 예약 발동.
SPIRIT_HEALTH_THRESHOLD = .50
SPIRIT_ERUPTION_SECONDS = .55
SPIRIT_FIRST_DELAY = 25.0
SPIRIT_INTERVAL = 25.0
SPIRIT_CHARGE = 5.0
SPIRIT_DOWN = 3.0
SPIRIT_REST = 1.2
SPIRIT_RANDOM_CUT_COUNT = 5
SPIRIT_RANDOM_HEIGHT = 420
SPIRIT_RANDOM_HALF_WIDTH = 44
SPIRIT_OPENING_RADIUS = 110  # 첫 묶음의 검흔 중심 분산 반경
SPIRIT_RANDOM_TILT = 240
SPIRIT_RANDOM_HIT = AttackData('혼기 난무', 1.0, .18, .45, 22, 0, 0, SPIRIT_RANDOM_HEIGHT)
# 각 묶음의 동시 검흔 수 / 예고 / 회수. 후반 가속, 피해는 묶음당 한 번.
SPIRIT_WAVES = ((4,.80,.32),(5,.75,.29),(6,.70,.26),(7,.60,.20),(8,.50,.16))
