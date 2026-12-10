"""Check engine identity independently of the name of the schema or extension."""

import ctypes
import os
import sys
import sqlite3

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
            if extension_path and os.path.isfile(extension_path) and os.path.isfile(path):
                assert not os.path.samefile(path, extension_path)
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


def linux_engine_image():
    """Resolve a public SQLite symbol through Python's own extension handle."""
    import _sqlite3

    class DlInfo(ctypes.Structure):
        _fields_ = [
            ("filename", ctypes.c_char_p),
            ("base", ctypes.c_void_p),
            ("symbol", ctypes.c_char_p),
            ("address", ctypes.c_void_p),
        ]

    handle = ctypes.CDLL(_sqlite3.__file__)
    try:
        version = handle.sqlite3_libversion
    except AttributeError:
        pytest.skip("Python's SQLite symbols are private")

    dladdr = ctypes.CDLL(None).dladdr
    dladdr.argtypes = [ctypes.c_void_p, ctypes.POINTER(DlInfo)]
    dladdr.restype = ctypes.c_int
    image = DlInfo()
    assert dladdr(version, ctypes.byref(image))
    return os.fsdecode(image.filename)


def test_sqlite_path_expected_image(connection, environ_enabled):
    """A controlled host can supply the exact loader spelling, or empty for NULL."""
    expected = os.getenv("INFOSCHEMA_EXPECT_SQLITE_PATH")
    if not environ_enabled:
        if expected is not None:
            pytest.fail("INFOSCHEMA_EXPECT_SQLITE_PATH requires SQLITE_ENABLE_ENVIRON")
        pytest.skip("requires SQLITE_ENABLE_ENVIRON")
    if expected is None:
        if not sys.platform.startswith("linux"):
            pytest.skip("set INFOSCHEMA_EXPECT_SQLITE_PATH for this host")
        expected = linux_engine_image()
    db = connection()
    assert db.execute(PATH_SQL).fetchone() == (expected or None,)
