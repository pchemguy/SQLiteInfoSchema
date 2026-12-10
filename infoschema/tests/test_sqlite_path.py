"""Check engine identity independently of the name of the schema or extension."""

from pathlib import Path
import sqlite3
import sys
import sysconfig

import pytest


PATH_SQL = "SELECT infoschema_sqlite_path()"


def test_sqlite_path_registration(connection, environ_enabled):
    db = connection(manual=True)
    signatures = db.execute(
        "SELECT type, narg, flags FROM pragma_function_list "
        "WHERE name='infoschema_sqlite_path'"
    ).fetchall()
    if environ_enabled:
        [(kind, arity, flags)] = signatures
        assert (kind, arity) == ("s", 0)
        assert flags & 0x200000  # SQLITE_INNOCUOUS
        with pytest.raises(sqlite3.OperationalError, match="wrong number"):
            db.execute("SELECT infoschema_sqlite_path(1)")
    else:
        assert signatures == []
        with pytest.raises(sqlite3.OperationalError, match="no such function"):
            db.execute(PATH_SQL)


def check_stats(db, relation, enabled, path):
    rows = db.execute(f"SELECT name, value FROM {relation}").fetchall()
    names = [name for name, _ in rows]
    if enabled:
        assert names[:3] == ["sqlite_version", "sqlite_path", "source_id"]
        assert names.count("sqlite_path") == 1
        assert rows[1][1] == path
    else:
        assert names[:2] == ["sqlite_version", "source_id"]
        assert "sqlite_path" not in names


@pytest.mark.parametrize("trusted", [0, 1])
def test_sqlite_path_lifetime(connection, extension_path, environ_enabled, trusted):
    db = connection(manual=True)
    db.execute(f"PRAGMA trusted_schema={trusted}")
    path = None
    if environ_enabled:
        path, = db.execute(PATH_SQL).fetchone()
        if path is not None:
            assert isinstance(path, str) and path
            if extension_path and Path(extension_path).is_file() and Path(path).is_file():
                assert not Path(path).samefile(extension_path)
        db.execute("CREATE VIEW main.engine AS " + PATH_SQL)
        assert db.execute("SELECT * FROM main.engine").fetchall() == [(path,)]

    db.execute("SELECT isa('meta', '_info')")
    for relation in ("infoschema_stats", "meta.stats_info"):
        check_stats(db, relation, environ_enabled, path)
    db.execute("DETACH meta")
    if environ_enabled:
        assert db.execute(PATH_SQL).fetchone() == (path,)
    db.execute("SELECT isa()")
    check_stats(db, "information_schema.stats", environ_enabled, path)


def bundled_sqlite(python, platform, multiarch=None, base_prefix=None):
    """Find SQLite relative to python.exe or bin/python without loading a library."""
    if platform == "win32":
        home = base_prefix or python.parent
        candidates = [
            home / "Library" / "bin" / "sqlite3.dll",  # Conda
            home / "DLLs" / "sqlite3.dll",            # CPython installer
            home / "sqlite3.dll",                     # Embeddable distribution
        ]
    else:
        prefix = base_prefix or python.parent.parent
        lib = prefix / "lib"
        if platform == "darwin":
            candidates = [lib / "libsqlite3.0.dylib", lib / "libsqlite3.dylib"]
        else:
            candidates = [lib / "libsqlite3.so.0"]
            if multiarch:
                candidates.append(lib / multiarch / "libsqlite3.so.0")
            candidates.extend([prefix / "lib64" / "libsqlite3.so.0", lib / "libsqlite3.so"])

    return next((path for path in candidates if path.is_file()), None)


@pytest.mark.parametrize("platform,executable,library", [
    ("win32", "python.exe", "Library/bin/sqlite3.dll"),
    ("win32", "python.exe", "DLLs/sqlite3.dll"),
    ("win32", "python.exe", "sqlite3.dll"),
    ("linux", "bin/python", "lib/libsqlite3.so.0"),
    ("linux", "bin/python3", "lib/x86_64-linux-gnu/libsqlite3.so.0"),
    ("linux", "bin/python3", "lib64/libsqlite3.so.0"),
    ("linux", "bin/python3", "lib/libsqlite3.so"),
    ("darwin", "bin/python3", "lib/libsqlite3.0.dylib"),
    ("darwin", "bin/python3", "lib/libsqlite3.dylib"),
])
def test_python_layout(tmp_path, platform, executable, library):
    python = tmp_path / executable
    expected = tmp_path / library
    expected.parent.mkdir(parents=True, exist_ok=True)
    expected.touch()
    assert bundled_sqlite(python, platform, "x86_64-linux-gnu") == expected
    venv = tmp_path / "venv" / ("Scripts" if platform == "win32" else "bin")
    assert bundled_sqlite(venv / python.name, platform, "x86_64-linux-gnu", tmp_path) == expected


def test_sqlite_path_expected_image(connection, environ_enabled):
    """Compare the reported engine with the one installed beside this Python."""
    if not environ_enabled:
        pytest.skip("requires SQLITE_ENABLE_ENVIRON")

    executable = Path(sys.executable)
    base = Path(sys.base_prefix) if sys.prefix != sys.base_prefix else None
    multiarch = sysconfig.get_config_var("MULTIARCH")
    expected = bundled_sqlite(executable, sys.platform, multiarch, base)
    if expected is None and "_sqlite3" in sys.builtin_module_names:
        expected = executable
    if expected is None:
        pytest.skip(f"No bundled SQLite library found relative to {executable}")

    db = connection()
    reported, = db.execute(PATH_SQL).fetchone()
    assert reported, f"Expected the SQLite engine at {expected}"
    # An embedded interpreter can retain the bare command name used to start it.
    if expected == executable and reported == executable.name:
        return
    actual = Path(reported)
    assert actual.is_file() and actual.samefile(expected), (reported, str(expected))
