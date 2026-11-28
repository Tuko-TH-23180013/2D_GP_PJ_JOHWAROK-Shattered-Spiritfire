# 장비창 데모

- `design_demo_v1`: image_gen 초기 시안과 프롬프트. 게임 적용 이미지는 아니다.
- `runtime_demo_v1`: 실제 SDL 기본/교체 화면 캡처. 검사 장비를 주입한 시연이다.
- `canvas.py`: 재사용 SDL 타깃으로 전체 패널 투명도/이동 처리.
- `field_prompt.py`: 기존 필드 아이템과 F 안내.
- 프로젝트 루트 `equipment_ui.py`: 버튼/배치/아이콘/비교 표시.
- 프로젝트 루트 `equipment_presentation.py`: 설정 가능한 시험 시간과 UI 독립 상태.

타이틀은 장비만 표시한다. 캐릭터와 아이템은 기존 데모 시트이며 슬롯은4칸이다. `tools/demo_equipment.py`로 실제 창 시연 가능.
