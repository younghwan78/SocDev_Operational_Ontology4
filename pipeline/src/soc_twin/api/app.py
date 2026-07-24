"""FastAPI read-model — altitude별 엔드포인트 (read-only A0~A2/A4).

렌더 함수 1:1 대응: /project/{id}/board ↔ renderBoard, /evidence ↔ renderEvidence(A4).
쓰기(Action/writeback)는 없음 — kinetic 층은 Phase 4.
"""
from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from ..config import settings
from ..ontology.store import OntologyStore
from ..queries import defect_heatmap, traceability
from . import service

app = FastAPI(title="soc-twin read-model", version="0.1.0")
_store = OntologyStore(settings.database_url)
_UI = Path(__file__).resolve().parents[3] / "app" / "index.html"


@app.get("/")
def ui() -> FileResponse:
    """API-연결 read-only 프론트(A0/A1/A4). 원본 프로토타입은 자립형 데모로 별도 보존."""
    return FileResponse(_UI)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/projects")
def projects() -> list[dict]:
    return _store.list_projects()


@app.get("/portfolio")
def portfolio() -> dict:
    """P0/P1 — worst-child 롤업 posture + 프로젝트 매트릭스 + systemic 패널."""
    from ..kpi.rollup import portfolio_summary
    return portfolio_summary(_store)


@app.get("/project/{project_id}/board")
def board(project_id: str) -> dict:
    if _store.project_summary(project_id) is None:
        raise HTTPException(status_code=404, detail=f"unknown project: {project_id}")
    return service.project_board(_store, project_id)


@app.get("/project/{project_id}/evidence")
def evidence(project_id: str, root: str = "REQ-ISP-001", depth: int = 2) -> dict:
    return traceability(_store, root, depth)


@app.get("/project/{project_id}/defect-heatmap")
def heatmap(project_id: str) -> list[dict]:
    return defect_heatmap(_store, project_id)
