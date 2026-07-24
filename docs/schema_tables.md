# 설계 노트 (문서 조립용 원자료)

## Object Types (MVP 12 + 확장 8)

MVP (Phase 1, Jira/Confluence + synthetic):
| Object Type | 핵심 속성 | Primary Source | 비고 |
|---|---|---|---|
| SoCProject | codename, node, market, 일정 | Confluence(수동) | 앵커 객체 |
| Subsystem | domain(MM/CPU/GPU…), owner | Confluence | |
| IPBlock | type, version, origin | Confluence/IP DB | MM: Codec/ISP/DPU/NPU |
| SpecRequirement | category, target, status, ver | Confluence | 문단→객체 추출 |
| UseCaseScenario | name, kpi_targets(fps/mW/ms) | Confluence | PPA 앵커 |
| SpecDocument | url, version, last_edit | Confluence | provenance 원본 |
| WorkItem | type, status, assignee, sprint | Jira | issue 1:1 |
| Defect | severity, found_stage, root_cause | Jira | WorkItem 서브타입 |
| Milestone | type(TO/ES/CS/MP), date | Jira/Confluence | gate 조건 보유 |
| Person | role, team | Jira/LDAP | |
| Team | domain, capacity | 조직도 | |
| Risk | prob, impact, mitigation | Confluence/Jira | |

확장 (Phase 2+, CI/Git/Lab 연동):
| Object Type | 핵심 속성 | Source |
|---|---|---|
| Commit | sha, repo, loc | Git/Gerrit |
| Build | artifact(RTL/FW/SW), config | CI |
| RegressionRun | platform(Sim/Emu/FPGA/Si), pass_rate, coverage | Farm DB |
| TestCase | suite, feature, owner | TC DB |
| PerfMeasurement | metric, value, unit, trace_ref | PMU/Perfetto lab |
| PowerMeasurement | rail, scenario, mW | 전력랩 |
| SiliconSample | lot, bin, revision | bring-up |
| Waiver | scope, expiry, approver | 검증 DB |

## Link Types (주요)
| Link | Cardinality | 의미 |
|---|---|---|
| SpecRequirement→IPBlock (allocated_to) | N:M | 요구 할당 |
| WorkItem→SpecRequirement (implements) | N:M | 추적성 핵심 |
| Commit→WorkItem (resolves) | N:1 | Git smart commit |
| RegressionRun→Build (validates) | N:1 | |
| Defect→IPBlock (located_in) | N:1 | 품질 히트맵 |
| PerfMeasurement→UseCaseScenario (measures) | N:1 | PPA 실측 연결 |
| Milestone→SpecRequirement (gates) | 1:N | exit criteria |
| WorkItem→WorkItem (blocks) | N:M | 일정 시뮬 입력 |

## Action Types (Kinetic layer)
| Action | 대상 | Writeback | 권한 |
|---|---|---|---|
| triage_defect | Defect | Jira 필드 갱신 | 검증 리드 |
| approve_waiver | Waiver | 검증DB + Jira 코멘트 | Arch/QA |
| allocate_requirement | Req↔IP | Confluence 표 갱신(수동 확인) | Architect |
| update_risk | Risk | Jira | PM |
| commit_ontology_change | 임의 객체 | 내부(트윈만) | Ontology steward |
| create_eco_workitem | WorkItem 생성 | Jira 생성 | Architect |

## 이벤트 모델 (OCEL 2.0 스타일)
event(type, time, attrs, objects[]) — 예:
- regression_completed: {run, build, platform, suite} 다중 객체 참조
- issue_transitioned: {workitem, person}
- spec_revised: {specdoc, requirement*}
- milestone_gate_review: {milestone, requirement*, defect*}
→ 단일 case-id 프로세스 마이닝의 flattening 문제 회피(객체 중심)

## KPI 체계
| 분류 | KPI | 트윈 산출 방식 |
|---|---|---|
| PPA | UseCase별 perf/power 목표 대비 실측 편차 | PerfMeasurement vs SpecRequirement.target |
| 품질 | 단계별 defect 유출률(sim→emu→si) | Defect.found_stage 전이 행렬 |
| 검증 | 기능 커버리지 수렴 속도, regression pass-rate 추세 | RegressionRun 시계열 |
| 흐름 | Spec→구현→검증 사이클 타임, WIP, 블로킹 체인 길이 | OCEL 마이닝 |
| 사양 | Spec churn(마일스톤 이후 요구 변경률) | SpecRequirement 버전 이벤트 |
| 자원 | Farm 활용률/대기시간, 팀 부하 | RegressionRun 큐 데이터 |
| 트윈 자체 | 온톨로지 커버리지(소스 대비 매핑률), 데이터 신선도, 승인 리드타임 | 메타 KPI |

## 로드맵 (5단계)
P0 정렬(2-4주): 기존 파일럿 인벤토리, ontology charter, 스튜어드 지정, 명명 규칙
P1 Semantic MVP(4-8주): Jira/Confluence 수집→12 object types read-only twin, synthetic OCEL 로그로 스키마 검증, 대시보드 1개(추적성)
P2 Kinetic(8-12주): Action types + Jira writeback(코멘트→필드 순), provenance 의무화, 거버넌스 보드
P3 Analytic(병행): OCPM, 커버리지 수렴 예측, 일정 몬테카를로 what-if
P4 Agentic(P2 이후): MCP tool server로 온톨로지 노출, Builder/Critic/HITL 루프, 분석 에이전트
P5 Scale: CI/Git/Lab 소스 연동 확대, 타 서브시스템/조직 연합(federated) 온톨로지, 성숙도 게이트

## Synthetic data 전략
- 스키마 먼저: object/link 타입 정의 → 생성기가 그 스키마 준수 데이터 생성 (SDV/faker + 프로세스 시뮬레이터)
- 실제 분포 모사: 과거 프로젝트 통계(이슈 처리시간 분포, defect 심각도 비율)를 파라미터로
- 용도: (1) 파이프라인/대시보드/에이전트 개발·테스트 (2) 시뮬레이션 캘리브레이션 (3) 민감데이터 없는 데모
- 주의: synthetic으로 검증한 KPI 로직은 실데이터 전환 시 재검증 필수
