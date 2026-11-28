# 독립 스테이지 데모

02는 방 구조 데모로 전환했으며 tools/build_pottery_rooms.py에서 재생성한다. 기존 build_stage_layouts.py는02를 덮어쓰지 않는다. structures=[left,bottom,right,top]은 단단한 천장/문 위 벽이며, platforms의 통과형 선반과 분리한다. 지상 출입구는 항상 열려 있고 포탈은(2440,100)에 있다.

환경v2: 08은 탈놀이 양측 회랑/중앙 무대, 09는 신수목 양측 뿌리/중앙 지상 제단으로 재구성했다. 둘 다2200×1000/12마리. tools/build_route_v2_layouts.py로 두 배치를 재생성한다. 나머지 기존4맵 생성기와 범위를 분리한다. art_theme은 고유 배경/소품에 연결하며 보스 두 방은 제외한다.

01 → 02 → 08 → 임시상점04 → 중간보스03 → 05 → 06 → 09 → 메인보스07 순서.
파일마다 크기·발판·적·보상 그룹·포탈·경유 지점·색상을 관리한다. 결계는 없다.
start_position=[x,y]로 높은 입구/중앙 입구를 지정한다. layout_concept는 설계 의도이며 게임 규칙을 바꾸지 않는다.
encounters는 입장 시 전부 생성되는 적의 배치 그룹이다. reward_x는 이전 구역 보상 좌표로 현재 사용하지 않는다. 보상은 맵 전체 완료 후 exit_position 앞에 생성한다.
좌표는 월드 왼쪽 아래 기준. platforms=[left,bottom,right,top,one_way].
spawn=[kind,x,y]이며 지상 적 y는 지지 발판 top과 일치해야 한다.
route=[player_left_x,feet_y]는 자동 실제 물리 검사와 시연의 경유 지점이며 자동 플레이 기능이 아니다.
보스 패턴은 유지한다. 쉼터는 임시 상점이며 최초 입장 시 지역1회 부활을 등록한다. 부활 시 상점으로 복귀하고 F로 사망한 맵을 새로 도전한다. 반복 처치 재화 획득을 허용한다.
실행 검사: unittest tests.test_platform_stages / tools/demo_platform_stages.py.
몬스터 수·단차90·포탈 위치·지도 크기는 밸런스 확정 전 시험 배치다.

파일 번호는 진행 순서가 아니며 map_route.ROOMS에서 순서를 지정합니다. 08/09는 독립 변형 데이터로 build_stage_layouts.py의 기존 4맵 재생성 대상에서 제외됩니다.
