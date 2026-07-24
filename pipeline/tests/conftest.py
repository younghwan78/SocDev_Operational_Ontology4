from __future__ import annotations

import pytest

from soc_twin.config import settings
from soc_twin.connectors.synthetic import SyntheticConnector
from soc_twin.mapping.fieldmap import FieldMap
from soc_twin.mapping.mapper import Mapper
from soc_twin.ontology.store import OntologyStore
from soc_twin.pipeline import ingest


def _db_available() -> bool:
    try:
        OntologyStore(settings.database_url).engine.connect().close()
        return True
    except Exception:
        return False


DB_AVAILABLE = _db_available()


@pytest.fixture(scope="session")
def bundle():
    """DB 없이도 되는 매핑 결과 (순수)."""
    fm = FieldMap.load("config/field_map.aurora.yaml")
    return Mapper(SyntheticConnector(), fm).run()


@pytest.fixture(scope="module")
def loaded_store() -> OntologyStore:
    if not DB_AVAILABLE:
        pytest.skip("Postgres 미가용 — 통합 테스트 스킵")
    store = OntologyStore(settings.database_url)
    ingest(store, reset=True)
    return store
