"""롤업 4원칙 (다중 프로젝트).

R1 worst-child: 포트폴리오 posture = 프로젝트 posture 중 최악 (평균 금지).
R2 정규화 posture: good→GO·warning→주의·serious→조건부·critical→NO-GO 집계.
R3 systemic: store.systemic_ip_risks (공용 IP ≥2 프로젝트 리스크).
R4 주의 라우팅: 프로젝트를 posture 최악순 정렬 (균등 나열 금지).
"""
from __future__ import annotations

from collections import Counter
from typing import Any

from ..ontology.store import OntologyStore
from .axes import RANK, axis_board, posture

# R2 정규화 매핑
VERDICT = {"good": "GO", "warning": "주의", "serious": "조건부", "critical": "NO-GO", "unknown": "—"}


def _worst(statuses: list[str]) -> str:
    cand = [s for s in statuses if s in RANK]
    return min(cand, key=lambda s: RANK[s]) if cand else "unknown"


def portfolio_summary(store: OntologyStore) -> dict[str, Any]:
    rows = []
    for p in store.list_projects():
        board = axis_board(store, p["id"])
        rows.append({
            "id": p["id"], "codename": p.get("codename"), "gate": p.get("gate"),
            "market": p.get("market"), "posture": posture(board),
            "verdict": VERDICT.get(posture(board), "—"),
            "axes": [{"axis": a["axis"], "status": a["status"], "source": a["source"]} for a in board],
        })

    # R4 주의 라우팅 — posture 최악순
    rows.sort(key=lambda r: RANK.get(r["posture"], 9))
    # R1 worst-child
    portfolio_posture = _worst([r["posture"] for r in rows])
    # R2 정규화 집계
    counts = Counter(r["verdict"] for r in rows)
    # R3 systemic
    systemic = store.systemic_ip_risks(min_projects=2)

    return {
        "posture": portfolio_posture,
        "verdict": VERDICT.get(portfolio_posture, "—"),
        "counts": {"GO": counts.get("GO", 0), "주의": counts.get("주의", 0),
                   "조건부": counts.get("조건부", 0), "NO-GO": counts.get("NO-GO", 0)},
        "n_projects": len(rows),
        "top": rows[0] if rows else None,          # 최우선(최악) 프로젝트
        "projects": rows,
        "systemic": systemic,
    }
