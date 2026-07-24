"""OCEL 2.0 빌더/검증 (순수, DB 불필요)."""
from datetime import datetime, timezone

from soc_twin.ocel.builder import build_ocel, validate_structure

_NOW = datetime(2026, 5, 1, tzinfo=timezone.utc)

ROWS = {
    "objects": [{"id": "D1", "type": "Defect"}, {"id": "IP1", "type": "IPBlock"}],
    "object_attributes": [{"object_id": "D1", "name": "severity", "value": "Critical", "valid_from": _NOW}],
    "o2o": [{"from_object": "D1", "to_object": "IP1", "qualifier": "located_in"}],
    "events": [{"id": "E1", "activity": "defect_found", "ts": _NOW}],
    "event_attributes": [{"event_id": "E1", "name": "found_stage", "value": "emulation"}],
    "e2o": [{"event_id": "E1", "object_id": "D1", "qualifier": "subject"},
            {"event_id": "E1", "object_id": "IP1", "qualifier": "located_in"}],
}


def test_build_ocel_structure():
    ocel = build_ocel(ROWS)
    assert {"objectTypes", "eventTypes", "objects", "events"} <= set(ocel)
    ev = ocel["events"][0]
    assert ev["type"] == "defect_found" and isinstance(ev["time"], str)
    assert {r["qualifier"] for r in ev["relationships"]} == {"subject", "located_in"}
    obj = next(o for o in ocel["objects"] if o["id"] == "D1")
    assert obj["relationships"][0] == {"objectId": "IP1", "qualifier": "located_in"}


def test_validate_passes_on_wellformed():
    assert validate_structure(build_ocel(ROWS)) == []


def test_validate_catches_dangling_reference():
    ocel = build_ocel(ROWS)
    ocel["events"][0]["relationships"].append({"objectId": "GHOST", "qualifier": "x"})
    problems = validate_structure(ocel)
    assert any("GHOST" in p for p in problems)
