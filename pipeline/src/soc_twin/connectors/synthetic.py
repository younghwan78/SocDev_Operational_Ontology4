"""SyntheticConnector — 소스형 합성을 SourceConnector 계약으로 노출.

사내 전환 시 이 파일을 JiraConnector/ConfluenceConnector로 교체한다. 하류는 불변.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Iterable

from ..synth import generators


class SyntheticConnector:
    def __init__(self) -> None:
        self._data = generators.fetch_all()

    def fetch_projects(self) -> list[dict[str, Any]]:
        return list(self._data["projects"])

    def fetch_issues(self, since: datetime | None = None) -> Iterable[dict[str, Any]]:
        return list(self._data["issues"])

    def fetch_pages(self, since: datetime | None = None) -> Iterable[dict[str, Any]]:
        return list(self._data["pages"])
