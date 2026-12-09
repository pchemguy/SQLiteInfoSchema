import os
import sqlite3

import pytest


@pytest.fixture
def connection(monkeypatch):
    def open_connection(*, manual=False, database=":memory:", uri=False):
        if manual:
            monkeypatch.setenv("OMIT_INFOSCHEMA_AUTOACTIVATE", "1")
        else:
            monkeypatch.delenv("OMIT_INFOSCHEMA_AUTOACTIVATE", raising=False)
        db = sqlite3.connect(database, uri=uri)
        connections.append(db)
        db.enable_load_extension(True)
        db.load_extension(os.environ["INFOSCHEMA_EXTENSION"])
        db.enable_load_extension(False)
        return db

    connections = []
    yield open_connection
    for db in connections:
        db.close()
