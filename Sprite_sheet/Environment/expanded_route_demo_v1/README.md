# 1지역 확장 연결 배경 데모

내장 image_gen으로 제작한 원본 PNG와 정확한 프롬프트다. 픽셀 편집 없이 게임에서 렌더한다.

- pottery.png / mill_prompt.txt: 작업실 독립 후 물레방앗간의 정비 공간·수로·큰 물레방아·탈놀이 예고 장막. 월드 고정 배경.
- cloister.png / cloister_prompt.txt: 곡간의 잔재→무너진 제의 건축물→장승 숲을 잇는 신규 배경. 월드 고정 배경.
- 옹기 작업장: pottery_rooms_demo_v1/background.png의 왼쪽35%를 런타임 clip으로 사용. 기존 원본 이미지 파일은 변경하지 않았다.

배경 속 기둥/선반/물은 비충돌 장식. 실제 발판·천장·문 위 벽은 stages JSON에서 관리한다. 최종 확정 에셋이 아니다.
