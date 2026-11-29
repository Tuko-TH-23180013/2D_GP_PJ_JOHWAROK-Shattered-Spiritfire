# 하회탈 혼기 축적·난무 시트

전체 게임 개발용 32프레임, 투명 PNG. imagegen으로 기존 design_human_boss.png의 오른쪽 뒤틀린 군모형 무사를 참고하여 제작했다. 8열×4행: 축적, 낮은 검 자세, 높은 되베기 자세, 대각 내려베기 자세. 각 공격 행은 준비3/타격2/회수3. 축적은 진입 후 마지막3프레임 유지 루프.

요청 요약: navy torn Joseon uniform, broken feather military hat, ivory Hahoe mask, crooked neck/clawed arms, consistent right-facing full body, no human reference figure, transparent background, separate charging and three sword motions, narrow icy blade trails only. 실제 맵 난무 검흔은 사용자 수정에 따라 무작위 대각선으로 별도 그린다.

원본 이미지 수정 없이 tools/inspect_hahoe_spirit.py가 알파 영역과 발 기준 메타데이터를 작성한다. 기존80프레임과 함께 시작 시 로드한다. runtime은 자동 SDL 입력/상태 주입 시연 캡처이며 직접 플레이 검증과 구분한다.
