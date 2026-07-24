# SoC 개발 Operational Ontology / Digital Twin

SoC 개발 **프로세스 자체**를 Palantir Foundry Ontology 스타일의 operational ontology / digital twin으로
모델링하고, 그 위에서 **게이트 리뷰 의사결정 UX**(단일 프로젝트 + 다중 프로젝트 포트폴리오)를
설계·프로토타이핑한 작업 패키지.

## 바로 열어보기 (더블클릭)

| 파일 | 무엇 |
|---|---|
| `prototypes/portfolio_twin_prototype.html` | **← 여기서 시작.** 12개 프로젝트 포트폴리오(P0/P1) → 프로젝트 트윈(A0~A4) 드릴. 상단 역할/묶기/렌즈/Δ/다크모드 전환, systemic 패널 클릭 |
| `prototypes/gate_review_twin_prototype.html` | 단일 프로젝트(Aurora) 게이트 리뷰 트윈 |
| `docs/01_research_reference.html` | 이론·표준·선행사례 리서치 (28개 소스 인용) |
| `docs/02_ux_design.html` | 단일 프로젝트 UX 설계 근거 (Altitude 모델, 스토리보드) |
| `docs/03_portfolio_demo_scenario.html` | 다중 프로젝트 검토 + 롤업 4원칙 + 5단계 데모 시나리오 |

전부 자립형 HTML(의존성 없음). 브라우저로 바로 열립니다.

## Claude Code로 이어서 작업하기

이 폴더에서 `claude` 실행 → `CLAUDE.md`가 자동 로드되어 전체 컨텍스트(설계 논지, 온톨로지 모델,
Altitude 구조, 롤업 원칙, 프로토타입 기술 구조, 추천 다음 단계)를 이어받습니다.

권장 첫 작업(택1):
1. 데이터 파이프라인 스켈레톤 — Jira/Confluence → object/link → OCEL 이벤트 로그
2. 프로토타입의 합성 데이터(`PROJECTS[]`)를 실 API 응답으로 교체 (read-only A0~A2부터)
3. 롤업 엔진(worst-child + systemic 탐지)을 서버 계산으로

## 구조

```
CLAUDE.md            프로젝트 컨텍스트 (Claude Code용)
README.md            이 파일
docs/                리서치 + UX 설계 문서 + 원자료(md)
prototypes/          클릭 가능한 HTML 프로토타입 2종
diagrams/            PlantUML 소스(.puml) + 렌더(.svg) 6종
screenshots/         프로토타입 참고 캡처
```

## 핵심 논지 (3줄)

1. 화면은 온톨로지(데이터)가 아니라 **결정**을 그린다 — 정박점은 게이트 리뷰.
2. 세부는 **고도(P0/P1/A0~A4)**를 낮추며 점진 공개. 모든 화면은 행동/다음 질문으로 끝난다.
3. 다중 프로젝트는 **최악 자식 지배 롤업**(평균 금지) + **cross-project systemic 탐지**.

## 상태

모든 데이터는 **합성(synthetic)**. 실 시스템 미연결. UX·구조 검증용 프로토타입 단계.
자세한 현황·다음 단계는 `CLAUDE.md` §7~§8 참조.
