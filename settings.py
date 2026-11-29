"""화면·시간·1단계 이동의 임시 설정. 전투 확정 수치가 아니다."""

WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
WINDOW_TITLE = "JOHWAROK - Old Dokkaebi"
TARGET_FPS = 60
MAX_DT = 0.05

# 1단계 조작감 확인용 임시값. 단위: 픽셀, 초.
MOVE_SPEED = 300.0
JUMP_SPEED = 620.0
GRAVITY = 1800.0
MAX_FALL_SPEED = 900.0
PHYSICS_STEP = 1.0 / 240.0
PLAYER_WIDTH = 36.0
PLAYER_HEIGHT = 64.0

# 2단계 대시 임시 조정값. 시간은 초, 속도는 px/s.
DASH_SPEED = 850.0
DASH_DURATION = 0.20
DASH_INVULNERABLE = 0.08
DASH_GAP = 0.08
DASH_RECHARGE = 1.0
DASH_MAX_CHARGES = 2

# 무기 전환 연출 동안 새 공격/재전환을 막는 임시 시간.
SWITCH_COOLDOWN = 3.0  # 실제 Space 전환 시작부터 다음 전환까지의 시험값.
SWITCH_DURATION = 0.18
SWITCH_INVULNERABLE = 0.10
