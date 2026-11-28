"""Configuracao do SQLAlchemy — engine e fabrica de sessoes.

A localizacao do arquivo SQLite e configuravel via variavel de ambiente
`EVENTFLOW_DATABASE_URL`, com um padrao local para desenvolvimento.
"""

from __future__ import annotations

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = os.environ.get("EVENTFLOW_DATABASE_URL", "sqlite:///eventflow.db")


class Base(DeclarativeBase):
    pass


def create_session_factory(database_url: str = DATABASE_URL) -> sessionmaker:
    connect_args = {"check_same_thread": False} if database_url.startswith("sqlite") else {}
    engine = create_engine(database_url, connect_args=connect_args)
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, expire_on_commit=False)
