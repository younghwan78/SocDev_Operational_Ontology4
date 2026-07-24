"""파이프라인 오케스트레이션 — 커넥터→매퍼→스토어 적재. 테스트/CLI 공용."""
from __future__ import annotations

from .connectors.base import SourceConnector
from .connectors.synthetic import SyntheticConnector
from .mapping.fieldmap import FieldMap
from .mapping.mapper import Mapper
from .ontology.models import Bundle
from .ontology.store import OntologyStore

DEFAULT_FIELD_MAP = "config/field_map.aurora.yaml"
PROJECT_ID = "proj:aur"


def build_bundle(connector: SourceConnector, field_map_path: str = DEFAULT_FIELD_MAP) -> Bundle:
    return Mapper(connector, FieldMap.load(field_map_path)).run()


def ingest(store: OntologyStore, connector: SourceConnector | None = None,
           field_map_path: str = DEFAULT_FIELD_MAP, reset: bool = True) -> Bundle:
    if reset:
        store.reset()
    else:
        store.create_schema()
    bundle = build_bundle(connector or SyntheticConnector(), field_map_path)
    store.load(bundle)
    return bundle
