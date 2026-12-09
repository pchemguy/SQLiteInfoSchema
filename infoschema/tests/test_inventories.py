from pathlib import Path
import re
import sqlite3

import pytest


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "docs/ai-logs/reflection/info_schema_fixed_sqlite.sql"
NAMES = ("collations", "compile_options", "functions", "modules", "pragmas",
         "databases", "main_schema")


@pytest.mark.parametrize("trusted", [0, 1])
def test_reference_queries(connection, trusted):
    db = connection(manual=True)
    db.executescript((HERE / "schema.sql").read_text())
    db.execute("ATTACH ':memory:' AS extra")
    db.create_function("app_function", 2, lambda x, y: x)
    db.create_collation("APP_COLLATION", lambda x, y: (x > y) - (x < y))
    db.execute("SELECT isa('meta', '_info')")
    db.execute(f"PRAGMA trusted_schema = {trusted}")
    source = SOURCE.read_text()
    views = db.execute("SELECT name FROM meta.sqlite_schema WHERE type='view'").fetchall()
    assert sorted(row[0] for row in views) == sorted(name + "_info" for name in NAMES)
    for name in NAMES:
        match = re.search(rf"CREATE VIEW main\.{name}__demo AS\s*(.*?;)", source, re.S)
        assert match, name
        expected = db.execute(match.group(1))
        actual = db.execute(f"SELECT * FROM meta.{name}_info")
        assert [c[0] for c in actual.description] == [c[0] for c in expected.description]
        assert actual.fetchall() == expected.fetchall(), name


def test_independent_scans_and_connections(connection):
    db = connection()
    other = connection()
    db.create_function("only_here", 1, str)
    query = "SELECT narg FROM information_schema.functions WHERE name = 'only_here'"
    assert db.execute(query).fetchall() == [(1,)]
    assert other.execute(query).fetchall() == []
    a = db.execute("SELECT * FROM information_schema.pragmas")
    b = db.execute("SELECT * FROM information_schema.pragmas")
    assert a.fetchone() == b.fetchone()
    assert a.fetchall() == b.fetchall()


def test_readonly_and_live_catalog(connection, tmp_path):
    path = tmp_path / "main.db"
    with sqlite3.connect(path) as writer:
        writer.execute("CREATE TABLE persisted(i)")
    writer.close()
    db = connection(database=path.as_uri() + "?mode=ro", uri=True)
    assert db.execute("SELECT name FROM information_schema.main_schema").fetchall() == [
        ("persisted",)]
    writable = connection()
    writable.execute("BEGIN")
    writable.execute("CREATE TABLE transient(x)")
    query = "SELECT name FROM information_schema.main_schema"
    assert writable.execute(query).fetchall() == [("transient",)]
    writable.rollback()
    assert writable.execute(query).fetchall() == []


def test_partial_activation_retry(connection):
    db = connection(manual=True)

    def deny_second_view(action, name, unused, schema, source):
        if action == sqlite3.SQLITE_CREATE_VIEW and name == "compile_options":
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK

    db.set_authorizer(deny_second_view)
    with pytest.raises(sqlite3.DatabaseError):
        db.execute("SELECT isa('meta')")
    db.set_authorizer(None)
    assert "meta" not in [row[1] for row in db.execute("PRAGMA database_list")]
    db.execute("SELECT isa('meta')")
    assert db.execute("SELECT count(*) FROM meta.sqlite_schema").fetchone() == (7,)


def test_authorizer_error_during_scan_and_retry(connection):
    db = connection()
    db.execute("CREATE TABLE example(x)")

    def deny_catalog(action, table, column, schema, source):
        if action == sqlite3.SQLITE_READ and schema == "main" and table == "sqlite_master":
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK

    db.set_authorizer(deny_catalog)
    with pytest.raises(sqlite3.DatabaseError):
        db.execute("SELECT * FROM information_schema.main_schema").fetchall()
    db.set_authorizer(None)
    assert db.execute("SELECT name FROM information_schema.main_schema").fetchall() == [
        ("example",)]
