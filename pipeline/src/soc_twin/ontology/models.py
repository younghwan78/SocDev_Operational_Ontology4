"""온톨로지 in-memory 표현 (pydantic) — 매퍼가 만들고 스토어가 적재한다.

Link 타입은 곧 OCEL O2O 관계다(qualifier = 링크 의미). 한 substrate, 두 뷰.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class OntObject(BaseModel):
    """온톨로지 object = OCEL object. provenance 필수."""
    id: str
    type: str
    created_at: datetime | None = None
    source_system: str
    source_id: str | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)  # name -> value (latest snapshot)


class OntLink(BaseModel):
    """온톨로지 Link = OCEL O2O 관계. qualifier = implements/located_in/gates/..."""
    from_id: str
    to_id: str
    qualifier: str
    source_system: str


class OntEvent(BaseModel):
    """OCEL event. e2o = (object_id, qualifier) 참여 역할."""
    id: str
    activity: str
    ts: datetime
    attributes: dict[str, Any] = Field(default_factory=dict)
    e2o: list[tuple[str, str]] = Field(default_factory=list)


class Bundle(BaseModel):
    """매퍼 산출 — 스토어 적재 단위."""
    objects: list[OntObject] = Field(default_factory=list)
    links: list[OntLink] = Field(default_factory=list)
    events: list[OntEvent] = Field(default_factory=list)

    def extend(self, other: "Bundle") -> None:
        self.objects.extend(other.objects)
        self.links.extend(other.links)
        self.events.extend(other.events)
