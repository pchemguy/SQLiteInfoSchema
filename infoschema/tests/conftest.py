from contextlib import closing
import os
import sqlite3

import pytest


@pytest.fixture(scope="session", autouse=True)
def clean_startup_names():
    with pytest.MonkeyPatch.context() as environment:
        environment.delenv("SQLITE_INFOSCHEMA_NAME", raising=False)
        environment.delenv("SQLITE_INFOSCHEMA_SUFFIX", raising=False)
        yield


@pytest.fixture(scope="session")
def extension_path():
    path = os.environ.get("INFOSCHEMA_EXTENSION")
    with closing(sqlite3.connect(":memory:")) as probe:
        has_isa = probe.execute(
            "SELECT 1 FROM pragma_function_list WHERE name = 'isa' AND narg = -1"
        ).fetchone()
    if has_isa and path:
        raise pytest.UsageError(
            "Python's SQLite already provides isa(). Unset INFOSCHEMA_EXTENSION "
            "to test it, or use a stock SQLite runtime to test the loadable extension."
        )
    if not has_isa and not path:
        raise pytest.UsageError(
            "Python's SQLite does not provide isa(). Use a core-enabled SQLite "
            "runtime or set INFOSCHEMA_EXTENSION to the loadable extension path."
        )
    return path


@pytest.fixture
def connection(monkeypatch, extension_path):
    def open_connection(*, manual=False, database=":memory:", uri=False):
        if manual:
            monkeypatch.setenv("SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE", "1")
        else:
            monkeypatch.delenv("SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE", raising=False)
        db = sqlite3.connect(database, uri=uri)
        connections.append(db)
        if extension_path:
            db.enable_load_extension(True)
            try:
                db.load_extension(extension_path)
            finally:
                db.enable_load_extension(False)
        return db

    connections = []
    yield open_connection
    for db in connections:
        db.close()


@pytest.fixture
def environ_enabled(connection):
    db = connection()
    enabled = db.execute(
        "SELECT 1 FROM pragma_module_list WHERE name = 'infoschema_environ'"
    ).fetchone() is not None
    expected = os.getenv("INFOSCHEMA_EXPECT_ENVIRON")
    if expected is not None:
        assert expected in ("0", "1")
        assert enabled == (expected == "1")
    return enabled
