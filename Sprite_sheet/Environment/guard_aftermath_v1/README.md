# 수비대의 마지막 흔적

imagegen 제작 투명4열×2행8종. 군모, 피 묻은 검/부러진 창, 찢어진 군기, 붕대/칼집, 옆으로 쓰러진 포졸, 창에 기대 무너진 포졸, 엎드린 포졸, 짚신/패찰. 조선 포졸을 참고한 어두운 남색·붉은 조끼 복식이며 역사 고증 완료를 뜻하지 않는다. 부상은 절제된 마른 피와 찢어진 옷으로 표현한다.

생성 지시: medium-resolution pixel art, intact motionless Joseon guards with dark uniforms and black hats, dried blood on weapons and sleeves, no exposed wounds; isolated transparent cells with grounded baseline. tools/inspect_guard_aftermath.py는 원본 PNG를 변경하지 않고 크롭 메타데이터만 작성한다.

guard_aftermath.py의 고정 배치: 초반 장비1종→작업장2종→물레방앗간3종→탈놀이 거리4종→상점 붕대/군모→전실 마지막 방어선7종. 보스 마당 가장자리에도2종. 모든 소품은 배경 장식이며 피해/보상/충돌/상호작용 없음. 위치 계산은 캐시하고 시작 시 이미지를 로드한다.

runtime은 tools/show_guard_aftermath.py의 실제 SDL 게임 캡처. 위치/AI 대기 fixture 사용, 직접 플레이 검증과 구분한다.
