from contextlib import ExitStack, closing, contextmanager
import os
import sqlite3

import pytest


@pytest.fixture(scope="session", autouse=True)
def clean_startup_settings():
    with pytest.MonkeyPatch.context() as environment:
        environment.delenv("SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE", raising=False)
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


@contextmanager
def initialized_database(extension_path, database=":memory:", *, uri=False):
    """Leave activation entirely to the SQLite build and its startup settings."""
    with closing(sqlite3.connect(database, uri=uri)) as db:
        if extension_path:
            db.enable_load_extension(True)
            try:
                db.load_extension(extension_path)
            finally:
                db.enable_load_extension(False)
        yield db


def check_build_setting(key, actual):
    expected = os.getenv(key)
    if expected is not None:
        assert expected in ("0", "1"), f"{key} must be 0 or 1"
        assert actual == (expected == "1"), f"{key}={expected}, observed {int(actual)}"


@pytest.fixture(scope="session")
def autoactivate(extension_path):
    """Observe a clean startup before any test changes the environment."""
    with initialized_database(extension_path) as db:
        active = any(row[1] == "information_schema" for row in db.execute("PRAGMA database_list"))
    check_build_setting("INFOSCHEMA_EXPECT_AUTOACTIVATE", active)
    return active


@pytest.fixture(scope="session")
def environ_enabled(extension_path):
    # Modules are registered on activation, even when startup was compiled out.
    with initialized_database(extension_path) as db:
        db.execute("SELECT isa()")
        enabled = db.execute(
            "SELECT 1 FROM pragma_module_list WHERE name = 'infoschema_environ'"
        ).fetchone() is not None
    check_build_setting("INFOSCHEMA_EXPECT_ENVIRON", enabled)
    return enabled


@pytest.fixture(scope="session")
def optional_views(extension_path, environ_enabled):
    """Derive the expected view names without inspecting the attached schema."""
    names = {"environ"} if environ_enabled else set()
    if extension_path:
        return names

    # A core can register sqlite3InfoschemaInit directly without a generated list.
    with closing(sqlite3.connect(":memory:")) as db:
        dispatcher, = db.execute(
            "SELECT sqlite_compileoption_used('EXTRA_AUTOEXT=sqlite3ExtraAutoExtInit')"
        ).fetchone()
    if dispatcher:
        names.add("autoexts")
    return names


@pytest.fixture
def raw_connection(extension_path):
    """Open under the test's current startup settings without calling isa()."""
    with ExitStack() as connections:
        def open_connection(*, database=":memory:", uri=False):
            return connections.enter_context(initialized_database(extension_path, database, uri=uri))

        yield open_connection


@pytest.fixture
def connection(raw_connection, autoactivate, monkeypatch):
    """Provide an active schema by default, or leave activation to the caller."""
    def open_connection(*, manual=False, database=":memory:", uri=False):
        with monkeypatch.context() as startup:
            if manual:
                startup.setenv("SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE", "1")
            db = raw_connection(database=database, uri=uri)
        if not manual and not autoactivate:
            db.execute("SELECT isa()")
        return db

    return open_connection
