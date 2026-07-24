"""store 행 → OCEL 2.0 JSON 구조 (순수 함수, DB 불필요 = 테스트 용이).

스토어가 정본, OCEL은 그 뷰. object relationships=o2o(Link), event relationships=e2o.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any


def _t(v: Any) -> Any:
    return v.isoformat() if isinstance(v, datetime) else v


def build_ocel(rows: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    # object attributes / relationships 그룹핑
    oattr: dict[str, list[dict]] = {}
    for r in rows["object_attributes"]:
        oattr.setdefault(r["object_id"], []).append(
            {"name": r["name"], "value": r["value"], "time": _t(r["valid_from"])}
        )
    orel: dict[str, list[dict]] = {}
    for r in rows["o2o"]:
        orel.setdefault(r["from_object"], []).append(
            {"objectId": r["to_object"], "qualifier": r["qualifier"]}
        )
    eattr: dict[str, list[dict]] = {}
    for r in rows["event_attributes"]:
        eattr.setdefault(r["event_id"], []).append({"name": r["name"], "value": r["value"]})
    erel: dict[str, list[dict]] = {}
    for r in rows["e2o"]:
        erel.setdefault(r["event_id"], []).append(
            {"objectId": r["object_id"], "qualifier": r["qualifier"]}
        )

    object_types = sorted({o["type"] for o in rows["objects"]})
    event_types = sorted({e["activity"] for e in rows["events"]})

    return {
        "objectTypes": [{"name": t, "attributes": []} for t in object_types],
        "eventTypes": [{"name": t, "attributes": []} for t in event_types],
        "objects": [
            {
                "id": o["id"],
                "type": o["type"],
                "attributes": oattr.get(o["id"], []),
                "relationships": orel.get(o["id"], []),
            }
            for o in rows["objects"]
        ],
        "events": [
            {
                "id": e["id"],
                "type": e["activity"],
                "time": _t(e["ts"]),
                "attributes": eattr.get(e["id"], []),
                "relationships": erel.get(e["id"], []),
            }
            for e in rows["events"]
        ],
    }


def validate_structure(ocel: dict[str, Any]) -> list[str]:
    """OCEL 2.0 JSON 최소 구조 검증 (pm4py 없이). 문제 목록 반환(빈 리스트=통과)."""
    problems: list[str] = []
    for key in ("objectTypes", "eventTypes", "objects", "events"):
        if key not in ocel:
            problems.append(f"missing top-level key: {key}")
    obj_ids = {o["id"] for o in ocel.get("objects", [])}
    if not obj_ids:
        problems.append("no objects")
    if not ocel.get("events"):
        problems.append("no events")
    for e in ocel.get("events", []):
        if "time" not in e or "type" not in e:
            problems.append(f"event {e.get('id')} missing time/type")
        for rel in e.get("relationships", []):
            if rel["objectId"] not in obj_ids:
                problems.append(f"event {e['id']} references unknown object {rel['objectId']}")
    for o in ocel.get("objects", []):
        for rel in o.get("relationships", []):
            if rel["objectId"] not in obj_ids:
                problems.append(f"object {o['id']} references unknown object {rel['objectId']}")
    return problems
