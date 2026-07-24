"""ConfluenceConnector — 사내 P1 구현 스텁.

구조화 requirement(표/매크로)만 우선 신뢰. 산문→SpecRequirement 추출은 온프레 LLM+HITL(별도).
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Iterable


class ConfluenceConnector:
    def __init__(self, base_url: str, token: str, space_key: str) -> None:
        self.base_url = base_url
        self.token = token
        self.space_key = space_key

    def fetch_projects(self) -> list[dict[str, Any]]:
        raise NotImplementedError("사내 P1")

    def fetch_issues(self, since: datetime | None = None) -> Iterable[dict[str, Any]]:
        return []

    def fetch_pages(self, since: datetime | None = None) -> Iterable[dict[str, Any]]:
        # 사내 P1: GET /wiki/rest/api/content?spaceKey=... expand=version,history,body.storage
        raise NotImplementedError("사내 P1: Confluence page + 구조화 requirement 추출")
