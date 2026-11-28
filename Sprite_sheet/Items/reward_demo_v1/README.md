# 보상 선택창 아이콘 데모

내장 image_gen으로 제작한9종 투명 픽셀 아이콘. 원본 PNG 수정 없음. 정확한 프롬프트는 prompt.txt, 알파 경계는 atlas.json.

행 순서: 어금니/붉은 매듭/부적, 철고리/장식추/돌패, 수호 매듭/호신경/푸른 방울.
tools/inspect_combo_sheet.ps1 -Directory '../Sprite_sheet/Items/reward_demo_v1' -Names items -RowEdges @(0,418,806,1254)로 메타데이터 추출.
reward_icons.py에서 아이템ID와 연결하고 선택창 후보/획득 이동 연출에 사용한다. 장비창 전체 아이콘 교체는 이번 범위에 포함하지 않는다.
