"""SourceConnector — Port/Adapter 경계.

하류 전부가 이 프로토콜에만 의존한다. 사내 전환 = SyntheticConnector → JiraConnector 교체.
반환 dict은 **소스(Jira/Confluence) 모양**이다 — 온톨로지 모양이 아니다(그래야 매핑 층이 검증된다).
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Iterable, Protocol, runtime_checkable


@runtime_checkable
class SourceConnector(Protocol):
    def fetch_projects(self) -> list[dict[str, Any]]:
        """프로젝트/스페이스 서술 목록 (Jira project + Confluence space에 대응)."""
        ...

    def fetch_issues(self, since: datetime | None = None) -> Iterable[dict[str, Any]]:
        """Jira REST v3 issue 모양 dict 스트림."""
        ...

    def fetch_pages(self, since: datetime | None = None) -> Iterable[dict[str, Any]]:
        """Confluence page 모양 dict 스트림 (구조화 requirement rows 포함)."""
        ...
