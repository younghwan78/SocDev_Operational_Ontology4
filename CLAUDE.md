# CLAUDE.md — SoC 개발 Operational Ontology / Digital Twin

> 이 파일은 Claude Code가 이 프로젝트를 이어받을 때 읽는 컨텍스트 메모리입니다.
> 새 세션에서 `claude`를 이 폴더에서 실행하면 자동으로 로드됩니다.

## 0. 프로젝트 한 줄 정의

SoC(멀티미디어 SoC) **개발 프로세스 자체**를 Palantir Foundry Ontology 스타일의
**operational ontology / digital twin**으로 모델링하고, 그 위에서 **게이트 리뷰 의사결정**을
돕는 UX(단일 프로젝트 + 다중 프로젝트 포트폴리오)를 설계·프로토타이핑한 작업.

- 대상은 칩(제품 트윈)·팹(제조 트윈)이 아니라 **개발 프로세스 트윈**이다. (업계 공백 = 기회)
- 소스 데이터: 초기엔 Jira/Confluence 계열 + 합성(synthetic) 데이터.
- 담당자: 시니어 SoC 멀티미디어 SW 아키텍트. PPA(Power/Perf/Latency) 관점 중시.

## 1. 핵심 설계 논지 (이걸 놓치면 안 됨)

1. **화면은 데이터 구조(온톨로지 그래프)가 아니라 "결정"을 그린다.**
   Palantir 문서도 온톨로지를 "데이터가 아니라 decision의 표현"으로 규정. 정박점(anchor)은
   **반복되는 결정 의식 = 마일스톤 게이트 리뷰**.
2. **Progressive disclosure by altitude.** 세부는 고도를 낮추며 점진적으로만 열린다.
3. **막다른 화면 금지 (so-what / now-what).** 모든 화면은 행동 또는 다음 질문으로 끝난다.
4. **양방향(kinetic) = twin의 조건.** 읽기 전용이면 대시보드. Action Type + writeback + HITL +
   decision lineage가 있어야 operational twin.
5. **다중 프로젝트 롤업은 "최악 자식 지배"(평균 금지) + cross-project systemic 탐지.**

## 2. Altitude 모델 (정보 구조의 뼈대)

포트폴리오 계층(cross-project):
- **P0 포트폴리오 판정** — 5초. posture 집계(N GO/조건부/NO-GO) + 최우선 프로젝트 + systemic 1건.
- **P1 포트폴리오 보드** — 프로젝트 매트릭스(6축 미니 히트맵) + 롤업 그룹핑(위험순/프로그램/공용IP) + systemic 패널.

프로젝트 계층(per-project, 재사용):
- **A0 판정** — 이 게이트 통과 가능한가 + systemic 역링크.
- **A1 상황판** — 6개 exit 축 신호등 + 추세 + Δ(지난 게이트 대비).
- **A2 워치리스트** — impact×likelihood 순 리스크 + "방치 시" 투영.
- **A3 선택지** — what-if(일정Δ·PPAΔ·잔존리스크) + Action 스테이징 → HITL.
- **A4 근거** — 추적성 체인(REQ→IP→TestCase→Defect). 그래프는 여기서만, "이웃"만.

전환점은 P1→A0("프로젝트 진입") 하나. 문법(판정→보드→드릴)은 전 계층 동일.

## 3. 롤업 4원칙 (다중 프로젝트)

- **R1 최악 자식 지배**: 부모 상태 = 자식 중 가장 나쁜 것. 평균/비율 금지.
- **R2 정규화 posture**: TO/ES/CS/MP 서로 다른 게이트를 공통 GO/조건부/주의/NO-GO로.
- **R3 cross-project systemic 탐지**: 공용 IP·공용 자원이 여러 프로젝트 동시 리스크면 승격. **포트폴리오 레벨 고유 가치.**
- **R4 주의 라우팅**: 12개 균등 표시가 아니라 봐야 할 소수로 시선 집중.

## 4. 도메인 온톨로지 (Object / Link / Action)

`docs/schema_tables.md`에 전체 표. 요약:

**Object Types (MVP 12 + 확장 8)** — SoCProject, Subsystem, IPBlock, SpecRequirement,
UseCaseScenario, SpecDocument, WorkItem, Defect, Milestone, Person/Team, Risk, Decision (MVP) /
Commit, Build, RegressionRun, TestCase, PerfMeasurement, PowerMeasurement, SiliconSample, Waiver (확장).

**핵심 Link** — Requirement→IPBlock(allocated_to), WorkItem→Requirement(implements, 추적성 백본),
Commit→WorkItem(resolves), RegressionRun→Build(validates), Defect→IPBlock(located_in),
PerfMeasurement→UseCaseScenario(measures), Milestone→Requirement(gates).

**Action Types (kinetic)** — triage_defect, approve_waiver, allocate_requirement, update_risk,
create_eco_workitem, commit_ontology_change. 전부 Jira/검증DB writeback + HITL + provenance.

**이벤트 모델** — OCEL 2.0 object-centric (단일 case-id 금지 — convergence/divergence 왜곡).
`event(type, time, attrs, objects[])`, E2O + O2O 관계.

## 5. 파일 인벤토리

```
docs/
  01_research_reference.html   # 이론·표준·선행사례 리서치(28 소스 인용). §1~§9.
  02_ux_design.html            # 단일 프로젝트 게이트 리뷰 UX 설계 근거(Altitude, Persona×Lens, 스토리보드).
  03_portfolio_demo_scenario.html # 다중 프로젝트 검토 + 롤업 4원칙 + 5단계 데모 시나리오.
  research_claims.md           # 소스별 추출 claim 원자료(검증 태그 참고).
  schema_tables.md             # 온톨로지 object/link/action/KPI/로드맵 표.
prototypes/
  gate_review_twin_prototype.html   # 단일 프로젝트 트윈(A0~A4). Aurora.
  portfolio_twin_prototype.html     # 포트폴리오(P0/P1) + 프로젝트 드릴. 12개 합성 프로젝트. ← 최신·상위본
diagrams/
  01_core_ontology / 02_layered_arch / 03_agent_loop / 04_lifecycle_thread
  05_storyboard / 06_rollup   (각 .puml 소스 + .svg 렌더)
screenshots/                  # 프로토타입 참고 캡처
```

`portfolio_twin_prototype.html`이 가장 상위 버전이다(단일 프로젝트 트윈을 프로젝트 계층으로 포함).

## 6. 프로토타입 기술 구조 (이어서 개발할 때)

- **자립형 단일 HTML**: 외부 의존성 0. vanilla JS. 빌드 스텝 없음. 브라우저로 바로 열림.
- **상태 저장 금지**: localStorage/sessionStorage 미사용(메모리 state 객체만). — 이식성 유지.
- **다크모드**: `prefers-color-scheme` + `data-theme` 토글 둘 다 지원.
- **상태 색상**: dataviz 표준 팔레트(good #0ca30c / warning #fab219 / serious #ec835a / critical #d03b3b),
  항상 아이콘·라벨 동반(색만으로 의미 전달 금지 = 색맹 안전).
- **데이터 모델**: `portfolio_twin_prototype.html`의 `PROJECTS[]`, `SYSTEMIC[]`, `AURORA_DIMS/RISKS/OPTS`,
  `PERSONAS`, 상태머신 `state{view,group,projId,altitude,selDim,selRisk,persona,lens,since,decisions}`.
  Aurora는 rich 데이터, 나머지 11개는 `projDims()/projRisks()`가 axes에서 생성.
- **렌더 함수**: `renderPortfolioVerdict/Board`(P0/P1), `renderProjectVerdict`, `renderBoard/Watch/Options/Evidence`(A0~A4).

PlantUML 렌더:
```
java -Djava.awt.headless=true -jar plantuml.jar -tsvg -charset UTF-8 diagrams/06_rollup.puml
```

## 7. 현재 상태 / 무엇이 합성인가

- ✅ 이론 리서치, UX 설계(단일+포트폴리오), 클릭 가능한 프로토타입 2종, 다이어그램 6종 완료.
- ✅ **사내 전환 계획 문서** `internal_docs/`(00~05): 현황·격차·목표 아키텍처·Phase 0~6 실행계획·결정레지스터·Direction A 설계.
- ✅ **`pipeline/` — Direction A 파이프라인 + Direction B/C 확장 구현 완료.** 합성(소스 모양, **5개 프로젝트**) → 매핑(field-map) →
  object/link + OCEL 2.0 → **PostgreSQL**(Docker :55433) → 6축 KPI(**def·sch·spec 3/6 실측**) +
  **롤업 4원칙(worst-child·정규화·systemic 탐지·위험순)** + OCEL export + **FastAPI read-model**(`/portfolio`·`/project/{id}/board`·evidence) +
  **브라우저 UI**(`GET /` — P0/P1 포트폴리오→A0/A1/A4 드릴). systemic: ISP v3.2가 3개 프로젝트에서 리스크→승격(프로토타입 SYSTEMIC[] 재현).
  uv+Python3.12+Alembic. pytest 47 통과. 사내 전환 = `connectors/jira.py` 구현 + field-map 실값 + DB URL 교체. 상세 `internal_docs/05`. GitHub: younghwan78/SocDev_Operational_Ontology4.
- ⚠️ **프로토타입·pipeline 데이터는 여전히 합성(synthetic).** 실 Jira/Confluence 미연결. cov/reg/ppa 3축은 랩 데이터(P2)라 미연결.
- ⚠️ 리서치 검증 단계가 사용량 한도로 일부 조기 종료 → `research_claims.md`의 '단일출처' 항목은 사내 인용 전 원문 확인 권장.

## 8. 추천 다음 단계 (Claude Code에서)

1. **데이터 파이프라인 (P1 스켈레톤)**: Jira REST + Confluence API → object/link 매핑 → OCEL 이벤트 로그.
   `schema_tables.md`의 매핑 초안이 출발점. Python(권장) 또는 Node.
2. **프로토타입 → 실앱**: 합성 `PROJECTS[]`를 API 응답으로 교체. 우선 read-only(A0~A2)만.
   상태머신·렌더 함수는 그대로 재사용 가능하도록 데이터 계층만 분리.
3. **롤업 엔진**: worst-child 롤업 + systemic 탐지(공용 IP/자원이 ≥2 프로젝트에서 리스크)를 서버 계산으로.
4. **Kinetic layer**: Action Type → Jira writeback(코멘트→필드→이슈 순) + provenance + HITL 승인 큐.
5. **에이전트 계층(후속)**: MCP 이중 서버(스키마용/데이터용 분리), Builder/Critic/Analyst.
   `docs/01_research_reference.html` §5 참고.

원칙: **UX 문법(Altitude/롤업)은 고정**하고 데이터·연동만 갈아끼운다. 게이트별(TO/ES/CS/MP)로는
exit 축·임계값만 데이터로 교체(구조 불변).

## 9. 컨벤션 / 주의

- 한국어 산출물. 문서는 prose 중심(불릿 남발 금지), 표·PlantUML 적극 사용.
- PPA(Power/Performance/Latency) 관점을 KPI·what-if에 항상 반영.
- 프로토타입 수정 시: 자립형 HTML·무의존성·localStorage 금지·다크모드·상태색 규칙 유지.
- 문서 톤: 필러 문구 없이 기술적 깊이. 기본 정의 생략.
