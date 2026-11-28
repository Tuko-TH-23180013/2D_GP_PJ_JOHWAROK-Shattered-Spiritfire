# 기본 방망이 공중 공격 데모 v1

- 내장 image_gen으로 기존 Hero_basic_combo_demo_v2/hero_basic_combo.png를 외형 참고하여 생성한 1254×1254 투명 PNG. 원본 픽셀 편집 없이 사용한다. 실제 생성 프롬프트는 prompt.txt.
- 3×3, 각418×418: 준비0~2 / 판정3~5 / 회수6~8. 무릎을 접은 공중 자세에서 전방 휘두르기와 회수. 지상 3연타와 달리 기존 공중 단타 규칙이다.
- atlas.json은 tools/inspect_combo_sheet.ps1로 알파 영역/발 위치를 읽어 추출했다. air_attack_visual.py의 몸통 X 기준점과 82/280 배율은 조정 가능한 시각 시험값이다.
- 공격 궤적은 기존 basic_combo_fx 첫 타의3프레임을 실제 공중 Attack.bounds에 맞춰 재사용한다. 준비 중 표시 없음, 회수 첫.08초 잔광. 피해·공격 시간·이동·공중 체공 규칙 변경 없음.
- 실제 SDL 시연: tools/demo_air_attack.py. 최종 확정 에셋이 아닌 데모다.
