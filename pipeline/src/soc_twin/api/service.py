"""read-model 조립 — 프로토타입 projDims/renderBoard가 소비할 형태로 board를 만든다.

posture = 연결(실측)축만의 worst-child. 미연결축은 판정에서 제외하되 화면엔 정직 표기.
"""
from __future__ import annotations

from typing import Any

from ..kpi.axes import axis_board, posture
from ..ontology.store import OntologyStore


def project_board(store: OntologyStore, project_id: str) -> dict[str, Any]:
    board = axis_board(store, project_id)
    proj = store.project_summary(project_id) or {"id": project_id}
    connected = [a for a in board if a["source"] == "connected"]
    return {
        "project": proj,
        "posture": posture(board),
        "axes": board,
        "meta": {
            "objects": store.counts()["objects"],
            "connected_axes": len(connected),
            "total_axes": len(board),
            "verdict_basis": f"{len(connected)}/{len(board)}축 실측 기준",
            "sample_root": store.sample_requirement(project_id),
        },
    }
