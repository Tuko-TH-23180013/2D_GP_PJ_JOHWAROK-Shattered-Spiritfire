# 하회탈 공격 이펙트

imagegen으로 제작한 투명36프레임(6열×6행). 평타 검광/발도 혼불/반월 원형 검무/초승달 투사체/난무 검흔/명중 섬광 순서. v1의 부드러운 회화풍을 사용자 요청에 따라 픽셀 덩어리·계단형 윤곽·청백/남보라 제한 팔레트로 수정했다. 이전 v1은 비교 원본이며 런타임은 v2만 사용한다.

생성 지시 요약: same 6x6 grid, moderately crisp pixel clusters, no airbrush haze, detailed curved ghostfire ribbons, true alpha; centered six-frame emergence/bloom/dissipation; no characters/text; no simple square particle substitute.

tools/inspect_hahoe_fx.py는 PNG를 변경하지 않고 알파96 이상 영역의 프레임별 크롭 메타데이터만 기록한다. 투명 여백을 제외한 외곽 크기를 실제 공격 범위에 맞춘다. 난무는 판정 평행사변형에 텍스처를 직접 매핑한다. 질감 내부의 빈 공간까지 개별 픽셀 피해 판정으로 쓰지는 않는다. 명중 섬광은 장식이며 공격 범위와 구분한다.

시작 시 선로딩, 최근접 샘플링. 실제 게임 시연은 tools/show_hahoe_fx.py와 tools/show_hahoe_spirit.py. runtime은 자동 SDL/상태 주입 캡처이며 사람 직접 플레이 검증이 아니다.
