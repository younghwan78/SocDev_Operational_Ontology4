"""field-map 로더 + dotted-path 리졸버. 설정 계층(회사별 방언)을 코드에서 분리한다."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


def resolve(root: Any, path: str) -> Any:
    """'fields.status.name' 같은 dotted path를 dict에서 안전 추출 (없으면 None)."""
    cur = root
    for part in path.split("."):
        if not isinstance(cur, dict):
            return None
        cur = cur.get(part)
        if cur is None:
            return None
    return cur


class FieldMap:
    def __init__(self, data: dict[str, Any]):
        self.data = data

    @classmethod
    def load(cls, path: str | Path) -> "FieldMap":
        return cls(yaml.safe_load(Path(path).read_text(encoding="utf-8")))

    @property
    def object_types(self) -> dict[str, Any]:
        return self.data.get("object_types", {})

    @property
    def links(self) -> dict[str, Any]:
        return self.data.get("links", {})

    def object_type_for(self, issue_type_name: str) -> str | None:
        for tname, spec in self.object_types.items():
            if issue_type_name in spec.get("from_issue_type", []):
                return tname
        return None

    def extract_attributes(self, obj_type: str, issue: dict) -> dict[str, Any]:
        spec = self.object_types.get(obj_type, {})
        out: dict[str, Any] = {}
        for name, path in spec.get("attributes", {}).items():
            val = resolve(issue, path)
            if val is not None:
                out[name] = val
        return out
