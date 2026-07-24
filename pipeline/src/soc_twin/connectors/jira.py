"""JiraConnector — 사내 P1 구현 스텁.

SyntheticConnector와 동일한 SourceConnector 계약. 여기만 채우면 실 Jira로 전환.
반환은 반드시 **Jira REST v3 issue 모양**이어야 매핑 층이 그대로 동작한다.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Iterable


class JiraConnector:
    def __init__(self, base_url: str, token: str, project_key: str) -> None:
        self.base_url = base_url
        self.token = token
        self.project_key = project_key

    def fetch_projects(self) -> list[dict[str, Any]]:
        raise NotImplementedError("사내 P1: GET /rest/api/3/project + Confluence space")

    def fetch_issues(self, since: datetime | None = None) -> Iterable[dict[str, Any]]:
        # 사내 P1: GET /rest/api/3/search?jql=project=... updated>=since  (webhook 우선, 폴링 fallback)
        raise NotImplementedError("사내 P1: Jira issue search + changelog expand")

    def fetch_pages(self, since: datetime | None = None) -> Iterable[dict[str, Any]]:
        raise NotImplementedError("Confluence는 ConfluenceConnector 사용")
