import sqlite3

import pytest

from contracts import rows


def schemas(db):
    return [name for _, name, _ in rows(db, "PRAGMA database_list")]


def test_activation_flags_and_arguments(db):
    flags = rows(db, "SELECT narg, flags FROM pragma_function_list WHERE name='isa' ORDER BY narg")
    assert [arity for arity, _ in flags] == [0, 1, 2]
    assert all(value & 0x80000 for _, value in flags)
    for args in [(None,), (1,), (b"x",), ("select",), ("main",), ("temp",),
                 ("0x",), ("bad-name",), ("x y",), ("x\x00y",), ("x", "q;"),
                 ("x", 1), ("NULL", None)]:
        placeholders = ",".join("?" for _ in args)
        with pytest.raises(sqlite3.OperationalError, match="isa:"):
            rows(db, f"SELECT isa({placeholders})", args)
    with pytest.raises(sqlite3.OperationalError, match="wrong number"):
        rows(db, "SELECT isa('', '', '')")
    assert schemas(db) == ["main"]


@pytest.mark.parametrize("trusted", [0, 1])
def test_activation_view_and_directonly(db, trusted):
    db.execute(f"PRAGMA trusted_schema={trusted}")
    db.executescript("""
        CREATE TABLE widget(id INTEGER PRIMARY KEY, code TEXT UNIQUE);
        CREATE VIEW deferred_activation AS SELECT isa();
        CREATE TRIGGER activate_after_insert AFTER INSERT ON widget BEGIN SELECT isa(); END;
    """)
    assert rows(db, "SELECT isa('metadata', 'app_')") == [(0,)]
    cursor = db.execute("SELECT * FROM metadata.app_main_schema")
    assert [column[0] for column in cursor.description] == ["rowid", "type", "name", "tbl_name", "sql"]
    assert cursor.fetchall() == rows(db, "SELECT * FROM main_sqlite_schema")
    with pytest.raises(sqlite3.OperationalError, match="unsafe use"):
        rows(db, "SELECT * FROM deferred_activation")
    with pytest.raises(sqlite3.OperationalError, match="unsafe use"):
        db.execute("INSERT INTO widget VALUES (1, 'a')")
    db.execute("SAVEPOINT schema_change")
    db.execute("CREATE TABLE staged(a)")
    assert rows(db, "SELECT name FROM metadata.app_main_schema WHERE name='staged'") == [("staged",)]
    db.execute("ROLLBACK TO schema_change")
    db.execute("RELEASE schema_change")
    assert rows(db, "SELECT name FROM metadata.app_main_schema WHERE name='staged'") == []


def test_repeated_activation_changes_reset_and_isolation(db, open_db):
    peer = open_db()
    assert rows(db, "SELECT isa('x', 'p')") == [(0,)]
    assert schemas(peer) == ["main"]
    db.execute("CREATE TABLE x.cookie(n)")
    assert rows(db, "SELECT isa('', 'p'), isa('X'), isa()") == [(0, 0, 0)]
    assert rows(db, "SELECT name FROM x.sqlite_schema WHERE name='cookie'") == [("cookie",)]
    assert rows(db, "SELECT isa('', 'q')") == [(0,)]
    assert rows(db, "SELECT name FROM x.sqlite_schema") == [("qmain_schema",)]
    assert rows(db, "SELECT isa('meta')") == [(0,)]
    assert schemas(db) == ["main", "meta"]
    assert rows(db, "SELECT name FROM meta.sqlite_schema") == [("qmain_schema",)]
    db.execute("DETACH meta")
    assert rows(db, "SELECT isa()") == [(0,)]
    assert rows(db, "SELECT name FROM meta.sqlite_schema") == [("qmain_schema",)]
    assert rows(peer, "SELECT isa()") == [(0,)]
    assert rows(db, "SELECT isa('nUlL')") == [(0,)]
    assert schemas(db) == ["main"]
    assert schemas(peer) == ["main", "information_schema"]
    assert rows(db, "SELECT isa()") == [(0,)]
    assert rows(db, "SELECT name FROM information_schema.sqlite_schema") == [("main_schema",)]


def test_activation_preserves_application_attachments(db):
    rows(db, "SELECT isa('meta', 'p')")
    db.execute("ATTACH ':memory:' AS occupied")
    db.execute("CREATE TABLE occupied.cookie(n)")
    with pytest.raises(sqlite3.OperationalError, match="already in use"):
        rows(db, "SELECT isa('OCCUPIED')")
    assert "meta" in schemas(db)
    db.execute("DETACH meta")
    db.execute("ATTACH ':memory:' AS META")
    db.execute("CREATE VIEW META.pmain_schema AS SELECT 1")
    with pytest.raises(sqlite3.OperationalError, match="already in use"):
        rows(db, "SELECT isa()")
    assert rows(db, "SELECT isa('NULL')") == [(0,)]
    assert rows(db, "SELECT * FROM META.pmain_schema") == [(1,)]
    assert rows(db, "SELECT name FROM occupied.sqlite_schema") == [("cookie",)]


def test_activation_transaction_boundaries(db):
    rows(db, "SELECT isa()")
    db.execute("BEGIN")
    assert rows(db, "SELECT isa()") == [(0,)]
    for sql in ("SELECT isa('metadata')", "SELECT isa('NULL')"):
        with pytest.raises(sqlite3.OperationalError, match="autocommit"):
            rows(db, sql)
    db.rollback()
    assert rows(db, "SELECT isa('NULL')") == [(0,)]
    db.execute("BEGIN")
    assert rows(db, "SELECT isa('NULL')") == [(0,)]
    with pytest.raises(sqlite3.OperationalError, match="autocommit"):
        rows(db, "SELECT isa()")
    db.rollback()
    assert rows(db, "SELECT isa()") == [(0,)]


@pytest.mark.parametrize("action", [sqlite3.SQLITE_ATTACH, sqlite3.SQLITE_CREATE_VIEW, sqlite3.SQLITE_DETACH])
def test_activation_sql_errors_and_recovery(db, action):
    rows(db, "SELECT isa('meta', 'p')")

    def authorizer(op, arg1, arg2, database, source):
        return sqlite3.SQLITE_DENY if op == action else sqlite3.SQLITE_OK

    db.set_authorizer(authorizer)
    with pytest.raises(sqlite3.DatabaseError, match="not authorized") as err:
        rows(db, "SELECT isa('second', 'q')")
    assert err.value.sqlite_errorcode == sqlite3.SQLITE_AUTH
    db.set_authorizer(None)
    assert schemas(db) == (["main", "meta"] if action == sqlite3.SQLITE_DETACH else ["main"])
    assert rows(db, "SELECT isa()") == [(0,)]
    assert rows(db, "SELECT name FROM meta.sqlite_schema") == [("pmain_schema",)]
    assert rows(db, "SELECT isa('second', 'q')") == [(0,)]
    assert schemas(db) == ["main", "second"]


def test_activation_catalog_lookup_ignores_same_named_application_table(db):
    rows(db, "SELECT isa('meta')")
    db.execute("CREATE TABLE pragma_database_list(seq, name, file)")
    db.execute("ATTACH ':memory:' AS occupied")
    with pytest.raises(sqlite3.OperationalError, match="already in use"):
        rows(db, "SELECT isa('occupied')")
    assert schemas(db) == ["main", "meta", "occupied"]


def test_activation_reports_failed_cleanup_without_claiming_attachment(db):
    def authorizer(op, arg1, arg2, database, source):
        if op in (sqlite3.SQLITE_CREATE_VIEW, sqlite3.SQLITE_DETACH):
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK

    db.set_authorizer(authorizer)
    with pytest.raises(sqlite3.DatabaseError, match="not authorized.*could not detach") as err:
        rows(db, "SELECT isa('meta')")
    assert err.value.sqlite_errorcode == sqlite3.SQLITE_AUTH
    db.set_authorizer(None)
    assert schemas(db) == ["main", "meta"]
    with pytest.raises(sqlite3.OperationalError, match="already in use"):
        rows(db, "SELECT isa('meta')")
    assert rows(db, "SELECT isa('NULL')") == [(0,)]
    assert schemas(db) == ["main", "meta"]
    db.execute("DETACH meta")
    assert rows(db, "SELECT isa('meta')") == [(0,)]
