"""Application handles and the native artifacts from the tested build."""
import filecmp
import os
from pathlib import Path
import sqlite3
import sys

import pytest


ROOT = Path(__file__).resolve().parents[2]


def loaded_library():
    if sys.platform == "win32":
        from sqlite3_dll_path import get_loaded_dll_path

        return get_loaded_dll_path("sqlite3.dll")
    paths = {
        Path(line.split(maxsplit=5)[5].strip()).resolve()
        for line in Path("/proc/self/maps").read_text().splitlines()
        if "/libsqlite3.so" in line
    }
    if len(paths) == 1:
        return paths.pop()
    pytest.fail(f"Expected one mapped SQLite library, found {paths}")


@pytest.fixture(scope="session")
def build_root():
    default = ROOT / "out" if sys.platform == "win32" else Path(sys.prefix).parent
    return Path(os.environ.get("INFOSCHEMA_BUILD", default)).resolve()


@pytest.fixture(scope="session")
def sqlite_runtime(build_root):
    built = build_root / ("bin/sqlite3.dll" if sys.platform == "win32" else "lib/libsqlite3.so.0")
    mapped = loaded_library()
    if not mapped or not built.is_file() or not filecmp.cmp(mapped, built, shallow=False):
        pytest.fail(f"{sys.executable} mapped {mapped}; expected the bytes of {built}")
    db = sqlite3.connect(":memory:")
    try:
        source_id, dispatcher = db.execute(
            "SELECT sqlite_source_id(), sqlite_compileoption_used('EXTRA_AUTOEXT')"
        ).fetchone()
        assert dispatcher == 1
        db.execute("SELECT 1 FROM infoschema_helper LIMIT 1").fetchone()
    finally:
        db.close()
    return mapped, source_id


@pytest.fixture
def omit_autoactivation(monkeypatch):
    monkeypatch.setenv("OMIT_INFOSCHEMA_AUTOACTIVATE", "1")


@pytest.fixture
def open_db(sqlite_runtime):
    handles = []

    def connect(path=":memory:"):
        db = sqlite3.connect(path, cached_statements=0)
        handles.append(db)
        return db

    yield connect
    for db in reversed(handles):
        db.close()


@pytest.fixture
def db(open_db):
    return open_db()


@pytest.fixture
def catalog(db):
    db.executescript(Path(__file__).with_name("catalog.sql").read_text(encoding="utf-8"))
    return db
