# Claude Code 킥오프 프롬프트 (복붙용)

이 폴더에서 `claude`를 실행한 뒤, 아래를 그대로 붙여넣으면 컨텍스트를 이어받아 시작합니다.

---

```
이 프로젝트는 SoC 개발 프로세스를 operational ontology / digital twin으로 만드는 작업이야.
먼저 CLAUDE.md와 docs/03_portfolio_demo_scenario.html, prototypes/portfolio_twin_prototype.html을
읽고 현재 설계와 프로토타입 구조를 파악해줘.

그다음 [아래 중 택1]을 진행하자:

(A) 데이터 파이프라인 스켈레톤: Jira REST + Confluence API에서 이슈/스펙을 읽어
    CLAUDE.md §4의 object/link 스키마로 매핑하고 OCEL 2.0 이벤트 로그를 생성하는
    Python 모듈을 만들어줘. 우선 합성 데이터로 end-to-end가 도는 구조부터.

(B) 프로토타입 실앱화: portfolio_twin_prototype.html의 합성 PROJECTS[]를 API 데이터 계층으로
    분리하고, 상태머신·렌더 함수는 재사용하면서 read-only(A0~A2)만 실데이터로 연결해줘.

(C) 롤업 엔진: worst-child 롤업 + systemic 탐지(공용 IP/자원이 ≥2 프로젝트에서 리스크)를
    서버 계산 모듈로 구현하고 단위 테스트를 붙여줘.

제약: UX 문법(Altitude 구조, 롤업 4원칙)은 고정. 데이터/연동만 갈아끼운다.
프로토타입은 자립형 HTML·무의존성·localStorage 금지·다크모드·상태색 규칙 유지.
```

---

## 참고: 이 작업이 만들어진 배경 (대화 요약)

1. **리서치** — Palantir Foundry Ontology(semantic/kinetic), BFO/ISO 23247/OCEL 2.0,
   DTO(van der Aalst), 반도체 digital thread, agentic twin(GraphRAG/MCP)까지 딥리서치.
   → `docs/01_research_reference.html`
2. **단일 프로젝트 UX** — "온톨로지 그래프를 홈에 그리면 실패한다"는 진단에서 출발,
   결정 중심 Altitude 모델(A0~A4)로 게이트 리뷰 UX를 설계.
   → `docs/02_ux_design.html` + `prototypes/gate_review_twin_prototype.html`
3. **다중 프로젝트** — 포트폴리오 층(P0/P1)을 얹고 최악-자식 롤업 + systemic 탐지 추가.
   → `docs/03_portfolio_demo_scenario.html` + `prototypes/portfolio_twin_prototype.html`

## 열린 이슈 / 결정 필요

- 실제 계층 정의 확정: 현재 가정은 포트폴리오 → 프로그램(제품 라인) → 프로젝트(SoC).
  조직 실제 구조(사업부/팀)와 다르면 P1 그룹핑 축을 조정.
- systemic 탐지 규칙 구체화: "공용 IP가 몇 개 프로젝트에서 어떤 심각도면 승격"의 임계값.
- 게이트 exit criteria 실제 값: 현재 6축(커버리지/defect/PPA/일정/spec/regression) 임계값은 예시.
- writeback 범위·권한: 어떤 Action을 누가, 어디까지 Jira에 역기록할지.
