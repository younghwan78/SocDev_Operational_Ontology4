# soc-twin — 데이터 파이프라인 스켈레톤 (Direction A, 합성)

SoC 개발 Operational Ontology의 세만틱 층을 **합성 소스 데이터**로 선구축한 파이프라인.
합성을 Jira/Confluence **소스 모양**으로 흘려, 사내 복귀 시 커넥터·field-map·DB 호스트만
교체하면 실데이터로 이어진다. 설계 정본: `../internal_docs/05_A_파이프라인_설계.md`.

## 실행

```bash
docker compose up -d postgres          # Docker Postgres (사내는 회사 인스턴스로 교체)
cp .env.example .env
uv sync                                # 의존성
uv run alembic upgrade head            # 스키마
uv run soc-twin run                    # 합성 생성 → 매핑 → 적재 → OCEL export
uv run soc-twin report                 # 검증 쿼리(추적성·히트맵·3/6축 KPI)
uv run soc-twin serve                  # FastAPI read-model (:8099) — 프론트가 소비
uv run pytest                          # 회귀 테스트 (43 passed)
```

## 파이프라인

```
합성 생성기(소스형) → SyntheticConnector → Mapper(+field_map.yaml)
  → objects/o2o(=Link) + Events(E2O) → PostgreSQL(=OCEL substrate)
  → 추적성 체인 · defect 히트맵 · 6축 KPI(def·sch·spec 실측 / cov·reg·ppa 미연결)
  → OCEL 2.0 export · FastAPI read-model(/project/{id}/board·evidence)
```

## read-model API (read-only A0~A2/A4)

| endpoint | 대응 altitude |
|---|---|
| `GET /portfolio` | P0/P1 — worst-child 롤업 posture + 프로젝트 매트릭스 + systemic 패널 |
| `GET /projects` | 프로젝트 목록 |
| `GET /project/{id}/board` | A0/A1 — posture(연결축 worst-child) + 6축 |
| `GET /project/{id}/evidence?root=&depth=` | A4 — 추적성 이웃 |
| `GET /project/{id}/defect-heatmap` | 품질 히트맵(프로젝트 범위) |

프론트 전환: 프로토타입 `PROJECTS[]`를 `GET /portfolio`·`/project/{id}/board` 응답으로 교체(상태머신·렌더 재사용).

**브라우저 UI (실데이터 read-only)**: `soc-twin serve` 후 <http://127.0.0.1:8099/> — API-연결 프론트
`app/index.html`이 **P0/P1 포트폴리오(판정·systemic·위험순 매트릭스) → 프로젝트 A0/A1/A4 드릴**을 실 파이프라인
데이터로 렌더(색맹 안전·다크모드). 원본 `../prototypes/*.html`은 자립형 오프라인 데모로 별도 보존(무의존성 유지).

사내 전환 시 바뀌는 것: `connectors/jira.py`·`confluence.py` 구현 + `config/field_map.<project>.yaml`
실값 + `.env`의 DB 호스트. 매핑·OCEL·스키마·쿼리·KPI는 불변.
