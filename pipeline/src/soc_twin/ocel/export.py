"""OCEL 2.0 JSON 파일 export + 선택적 pm4py 검증."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..ontology.store import OntologyStore
from .builder import build_ocel, validate_structure


def export_ocel(store: OntologyStore, path: str | Path) -> dict[str, Any]:
    ocel = build_ocel(store.export_rows())
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(ocel, ensure_ascii=False, indent=2), encoding="utf-8")
    return ocel


def try_pm4py_summary(path: str | Path) -> str | None:
    """pm4py 설치 시(--extra ocpm) OCEL을 로드해 object type/이벤트 수 요약. 없으면 None."""
    try:
        import pm4py  # type: ignore
    except Exception:
        return None
    ocel = pm4py.read_ocel2_json(str(path))
    return f"pm4py OK — events={len(ocel.events)} objects={len(ocel.objects)}"


__all__ = ["export_ocel", "validate_structure", "try_pm4py_summary"]
