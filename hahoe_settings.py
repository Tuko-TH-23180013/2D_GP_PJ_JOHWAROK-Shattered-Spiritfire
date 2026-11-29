"""중간보스 구체화 1차 시험값. 평타/표현 수치는 이후 스킬과 함께 조정."""
from attack import AttackData

BODY_WIDTH = 54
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
