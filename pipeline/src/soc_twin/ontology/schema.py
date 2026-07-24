"""SQLAlchemy Core 스키마 — OCEL 2.0 네이티브 = 온톨로지 substrate.

이 metadata가 Alembic autogenerate의 target이자 테스트의 create_all 대상.
DDL 정본은 internal_docs/05_A_파이프라인_설계.md §4.
"""
from __future__ import annotations

from sqlalchemy import (
    Column,
    ForeignKey,
    Index,
    Integer,
    MetaData,
    Table,
    Text,
    TIMESTAMP,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB

metadata = MetaData()

# 객체 = 온톨로지 object = OCEL object
objects = Table(
    "objects",
    metadata,
    Column("id", Text, primary_key=True),
    Column("type", Text, nullable=False),
    Column("created_at", TIMESTAMP(timezone=True)),
    Column("source_system", Text, nullable=False),  # provenance
    Column("source_id", Text),
    Column("ingested_at", TIMESTAMP(timezone=True), server_default=func.now(), nullable=False),
    Column("version", Integer, nullable=False, server_default="1"),
)

# OCEL 2.0 시변(time-varying) 속성
object_attributes = Table(
    "object_attributes",
    metadata,
    Column("object_id", Text, ForeignKey("objects.id"), primary_key=True),
    Column("name", Text, primary_key=True),
    Column("value", JSONB),
    Column("valid_from", TIMESTAMP(timezone=True), primary_key=True),
)

# = Link 타입 (implements / located_in / gates / blocks / allocated_to / belongs_to ...)
o2o = Table(
    "o2o",
    metadata,
    Column("from_object", Text, ForeignKey("objects.id"), primary_key=True),
    Column("to_object", Text, ForeignKey("objects.id"), primary_key=True),
    Column("qualifier", Text, primary_key=True),
    Column("source_system", Text, nullable=False),
    Column("ingested_at", TIMESTAMP(timezone=True), server_default=func.now(), nullable=False),
)

events = Table(
    "events",
    metadata,
    Column("id", Text, primary_key=True),
    Column("activity", Text, nullable=False),
    Column("ts", TIMESTAMP(timezone=True), nullable=False),
)

event_attributes = Table(
    "event_attributes",
    metadata,
    Column("event_id", Text, ForeignKey("events.id"), primary_key=True),
    Column("name", Text, primary_key=True),
    Column("value", JSONB),
)

# 이벤트-객체 참여(역할): subject / actor / located_in / gated / open ...
e2o = Table(
    "e2o",
    metadata,
    Column("event_id", Text, ForeignKey("events.id"), primary_key=True),
    Column("object_id", Text, ForeignKey("objects.id"), primary_key=True),
    Column("qualifier", Text, primary_key=True),
)

Index("ix_obj_type", objects.c.type)
Index("ix_o2o_qual", o2o.c.qualifier)
Index("ix_e2o_obj", e2o.c.object_id)
