"""검증 쿼리 프레젠테이션 — 추적성 이웃 · defect 히트맵을 리포트 형태로 조립."""
from __future__ import annotations

from typing import Any

from .ontology.store import OntologyStore


def traceability(store: OntologyStore, root_id: str, max_depth: int = 2) -> dict[str, Any]:
    edges = store.neighborhood(root_id, max_depth)
    labels = store.labels()
    return {"root": root_id, "root_label": labels.get(root_id, root_id),
            "edges": edges, "labels": labels}


def defect_heatmap(store: OntologyStore, project_id: str | None = None) -> list[dict[str, Any]]:
    """IPBlock별 severity pivot (crit/major/minor). project_id 주면 그 프로젝트 범위."""
    raw = store.defect_heatmap(project_id)
    labels = store.labels()
    pivot: dict[str, dict[str, Any]] = {}
    for r in raw:
        ip = r["ip_id"]
        row = pivot.setdefault(ip, {"ip": ip, "label": labels.get(ip, ip),
                                    "Critical": 0, "Major": 0, "Minor": 0})
        sev = r["severity"] or "Unknown"
        row[sev] = row.get(sev, 0) + r["n"]
    return sorted(pivot.values(), key=lambda x: (-x["Critical"], -x["Major"], x["ip"]))
