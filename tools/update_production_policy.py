from pathlib import Path

root=Path(__file__).resolve().parents[1]
note='사용자 확정(2026-11-29): `aa0a534d21a29a71c59122afd17d7356cf1e3ce8` 다음 커밋부터 전체 게임 개발이다. 이후 개발·에셋·커밋에 데모 표기를 붙이지 않는다. 시험 수치·시안·미정 구분은 유지한다. 기존 demo 파일 경로와 과거 기록은 호환성과 이력 보존을 위해 유지한다.'
p=root/'AGENTS.md';s=p.read_text(encoding='utf-8')
s=s.replace('## 현재 출발점','## 현재 개발 기준\n\n'+note+'\n\n아래 초기 환경은 과거 인계 기록이며 실제 상태는 STATUS.md를 따른다.\n\n## 현재 출발점')
s=s.replace(' 아이콘이 데모이면 적용 커밋과 기록에 데모를 명시한다.',' 시안과 실제 적용 결과를 구분한다.')
s=s.replace('- 현재 제공된 스프라이트는 데모 리소스다. 관련 적용 커밋 제목과 작업 기록에 `데모`를 명시하고 최종 확정 에셋으로 표현하지 않는다.','- 기준 커밋 이후 스프라이트 작업도 전체 게임 개발이다. 커밋 제목에 `데모`를 붙이지 않는다. 전체 게임 개발이 최종 밸런스·아트 확정을 의미하지는 않는다.')
p.write_text(s,encoding='utf-8')
p=root/'README.md';s=p.read_text(encoding='utf-8');a,b=s.split('\n',1);p.write_text(a+'\n\n'+note+' 최신 구현은 [STATUS](docs/STATUS.md)를 따른다.\n'+b,encoding='utf-8')
p=root/'docs/JOHWAROK_2차기획.md';s=p.read_text(encoding='utf-8').replace('문서 버전 v0.91','문서 버전 v0.92');s=s.replace('## 1. 문서 목적과 관리','## 1. 문서 목적과 관리\n\nv0.92 변경 이력(2026-11-29): '+note);p.write_text(s,encoding='utf-8')
p=root/'docs/STATUS.md';s=p.read_text(encoding='utf-8');a,b=s.split('\n',1);p.write_text(a+'\n\n## 2026-11-29 전체 게임 개발 기준과 이력 정리\n- 사용자 지정 aa0a534 다음 83개 커밋 중 48개 메시지의 데모 표기를 수정했다. 트리·커밋 수·작성자·작성/커밋 날짜를 보존했다. 복구 브랜치는 backup/before-production-labels-20261129. 원격 푸시 없음. 로컬 원격 추적 정보 기준 수정 구간은 미푸시 이력이다.\n- AGENTS/README/2차기획 v0.92에 전체 게임 개발 기준 명시. 기존 파일 경로와 과거 실행 기록 보존. 게임 변경 없는 이력/문서 작업이므로 실행 시연 생략.\n'+b,encoding='utf-8')
