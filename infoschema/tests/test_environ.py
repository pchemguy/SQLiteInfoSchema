"""Exercise the optional native inventory without logging the host environment."""

from contextlib import closing
import json
import os
import sqlite3
import subprocess
import sys

import pytest


def test_environ_build(connection, environ_enabled):
    db = connection()
    views = db.execute(
        "SELECT name FROM information_schema.sqlite_schema WHERE name = 'environ'"
    ).fetchall()
    assert views == ([("environ",)] if environ_enabled else [])
    if not environ_enabled:
        for relation in ("infoschema_environ", "information_schema.environ"):
            with pytest.raises(sqlite3.OperationalError, match="no such table"):
                db.execute(f"SELECT name FROM {relation}")


@pytest.mark.parametrize("trust", [0, 1])
def test_environ_scans(extension_path, environ_enabled, trust):
    if not environ_enabled:
        pytest.skip("requires SQLITE_ENABLE_ENVIRON")

    # Use a child process so changes cannot race with other users of the
    # pytest process environment. Keep the host's loader and Python settings.
    env = {k: v for k, v in os.environ.items() if k.upper() in {
        "SYSTEMROOT", "PATH", "LD_LIBRARY_PATH", "DYLD_LIBRARY_PATH",
        "PYTHONHOME", "PYTHONPATH", "TEMP", "TMP", "LANG", "LC_ALL",
    }}
    env["IS_TEST_EMPTY"] = ""
    subprocess.run(
        [sys.executable, __file__, extension_path or "", str(trust)],
        env=env, check=True,
    )


def check_values(db):
    assert db.execute("SELECT value FROM infoschema_environ "
                      "WHERE name='IS_TEST_EMPTY'").fetchall() == [("",)]
    sep = os.pathsep
    cases = [
        ("a=b=c", "a=b=c"),
        ('"unchanged"', '"unchanged"'),
        (sep.join(["", " ", '""', '"  "', ""]), []),
        (sep.join(["", "one", ""]), ["one"]),
        (sep.join([" one ", '" two "']), [" one ", " two "]),
        (sep.join(["a", " ", "b", "a"]), ["a", "b", "a"]),
        (sep.join(['  "two words" ', 'a"b', r'c\"d']), ["two words", 'a"b', 'c"d']),
        (sep.join(["a\tb", "c\nd", "x\x01y"]), ["a\tb", "c\nd", "x\x01y"]),
        (sep.join(["a=b", "caf\u00e9", "\U0001f600"]), ["a=b", "caf\u00e9", "\U0001f600"]),
        (sep.join(["end\\", r"\\server\share", "x"]), ["end\\", r"\\server\share", "x"]),
        ("https://example.org", "https://example.org" if sep == ";" else ["https", "//example.org"]),
    ]
    if sep == ";":
        cases.append((r'"C:\Program Files\bin";;  ;D:\tools;', [r"C:\Program Files\bin", r"D:\tools"]))
    for value, expected in cases:
        os.environ["IS_TEST_VALUE"] = value
        for relation in ("infoschema_environ", "meta.environ_x", "main.env_probe"):
            result = db.execute(f"SELECT * FROM {relation} WHERE name='IS_TEST_VALUE'")
            assert [c[0] for c in result.description] == ["name", "value"]
            [(name, actual)] = result.fetchall()
            assert name == "IS_TEST_VALUE" and isinstance(actual, str)
            assert (json.loads(actual) if isinstance(expected, list) else actual) == expected


def check_snapshots(db):
    for i in range(5):
        os.environ[f"IS_SCAN_{i}"] = "old"
    query = "SELECT rowid, value FROM infoschema_environ WHERE name GLOB 'IS_SCAN_*'"
    first = db.execute(query)
    initial = first.fetchone()
    for i in range(5):
        os.environ[f"IS_SCAN_{i}"] = "new"
    assert [v for _, v in db.execute(query)] == ["new"] * 5
    original = [initial, *first.fetchall()]
    assert [v for _, v in original] == ["old"] * 5
    assert len({rid for rid, _ in original}) == 5
    assert db.execute("SELECT min(rowid) FROM infoschema_environ").fetchone() == (1,)


def check_size_limit(db):
    if not hasattr(db, "setlimit"):
        return

    os.environ["IS_TEST_LONG"] = "first" + os.pathsep + "x" * 8192
    query = "SELECT value FROM infoschema_environ WHERE name='IS_TEST_LONG'"
    limit = db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 1024)
    try:
        with pytest.raises(sqlite3.DataError):
            db.execute(query).fetchone()
    finally:
        db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, limit)
    assert json.loads(db.execute(query).fetchone()[0]) == ["first", "x" * 8192]


def exercise_inventory(path, trust):
    with closing(sqlite3.connect(":memory:")) as db:
        if path:
            db.enable_load_extension(True)
            db.load_extension(path)
            db.enable_load_extension(False)
        db.execute(f"PRAGMA trusted_schema = {trust}")
        db.execute("SELECT isa()")
        db.execute("DETACH information_schema")
        db.execute("SELECT isa('meta', '_x')")
        db.execute("CREATE VIEW main.env_probe AS SELECT * FROM infoschema_environ")
        check_values(db)
        check_snapshots(db)
        check_size_limit(db)
        if os.supports_bytes_environ:
            os.environb[b"IS_TEST_BYTES"] = b"bad\xff:\xe0\x80\x80"
            raw, = db.execute("SELECT value FROM infoschema_environ "
                              "WHERE name='IS_TEST_BYTES'").fetchone()
            assert json.loads(raw) == ["bad\ufffd", "\ufffd" * 3]
        for relation in ("infoschema_environ", "meta.environ_x"):
            with pytest.raises(sqlite3.OperationalError):
                db.execute(f"DELETE FROM {relation}")
        db.execute("DETACH meta")
        db.execute("SELECT isa()")
        assert db.execute("SELECT count(*) FROM information_schema.environ "
                          "WHERE name='IS_TEST_VALUE'").fetchone() == (1,)


if __name__ == "__main__":
    exercise_inventory(sys.argv[1], int(sys.argv[2]))
