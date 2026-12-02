from contextlib import closing
import os
import sqlite3
import sys

import pytest

from contracts import rows


@pytest.fixture
def db(open_db, omit_autoactivation):
    return open_db()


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
    assert rows(db, "SELECT isa()") == [(0,)]
    db.rollback()
    assert rows(db, "SELECT * FROM information_schema.main_schema") == []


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


ENV = "OMIT_INFOSCHEMA_AUTOACTIVATE"


@pytest.fixture
def set_startup_environment(monkeypatch):
    if sys.platform != "win32":
        def set_value(value):
            if value is None:
                monkeypatch.delenv(ENV, raising=False)
            else:
                monkeypatch.setenv(ENV, value)
        yield set_value
        return

    # Exercise process-wide changes from a Win32 host as well as an empty value.
    import ctypes
    from ctypes import wintypes

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    get_value = kernel.GetEnvironmentVariableW
    get_value.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD]
    get_value.restype = wintypes.DWORD
    update = kernel.SetEnvironmentVariableW
    update.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
    update.restype = wintypes.BOOL
    original = ctypes.create_unicode_buffer(32768)
    ctypes.set_last_error(0)
    size = get_value(ENV, original, len(original))
    saved = None if size == 0 and ctypes.get_last_error() == 203 else original.value

    def set_value(value):
        if not update(ENV, value):
            raise ctypes.WinError(ctypes.get_last_error())

    try:
        yield set_value
    finally:
        set_value(saved)


def test_autoactivation_at_each_open(open_db, set_startup_environment):
    omitted = os.environ.get("INFOSCHEMA_TEST_COMPILE_OMIT") == "1"
    set_startup_environment(None)
    first = open_db()
    set_startup_environment("0")
    opted_out = open_db()
    set_startup_environment("")
    third = open_db()
    assert schemas(opted_out) == ["main"]
    for handle in (first, third):
        assert schemas(handle) == (["main"] if omitted else ["main", "information_schema"])
        if not omitted:
            assert rows(handle, "SELECT * FROM information_schema.main_schema") == []
            assert rows(handle, "SELECT name FROM is__databases") == [("main",), ("information_schema",)]
            assert rows(handle, "SELECT value FROM is__stats WHERE name='database_count'") == [(2,)]
    assert rows(opted_out, "SELECT isa()") == [(0,)]
    assert rows(opted_out, "SELECT narg FROM is__functions WHERE name='isa' ORDER BY narg") == [(0,), (1,), (2,)]
    assert rows(opted_out, "SELECT * FROM information_schema.main_schema") == []


def test_autoactivation_open_failure(open_db, tmp_path, set_startup_environment):
    bad = tmp_path / "not-a-database.db"
    bad.write_bytes(b"not a database header" * 25)
    set_startup_environment(None)
    if os.environ.get("INFOSCHEMA_TEST_COMPILE_OMIT") == "1":
        with closing(sqlite3.connect(bad)) as handle:
            assert schemas(handle) == ["main"]
        return
    with pytest.raises(sqlite3.DatabaseError, match="not a database") as error:
        sqlite3.connect(bad)
    assert error.value.sqlite_errorcode == sqlite3.SQLITE_NOTADB
    set_startup_environment("1")
    with closing(sqlite3.connect(bad)) as handle:
        assert schemas(handle) == ["main"]
    assert schemas(open_db()) == ["main"]


def test_autoactivation_with_readonly_main(sqlite_runtime, tmp_path, set_startup_environment):
    path = tmp_path / "readonly.db"
    set_startup_environment("1")
    with closing(sqlite3.connect(path)) as setup:
        setup.execute("CREATE TABLE example(value)")
    set_startup_environment(None)
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as handle:
        if os.environ.get("INFOSCHEMA_TEST_COMPILE_OMIT") == "1":
            assert rows(handle, "SELECT isa()") == [(0,)]
        assert rows(handle, "SELECT name FROM information_schema.main_schema") == [("example",)]
        with pytest.raises(sqlite3.OperationalError, match="readonly"):
            handle.execute("DROP TABLE example")


@pytest.mark.parametrize("outer", ["savepoint", "transaction"])
@pytest.mark.parametrize("finish", ["commit", "rollback"])
def test_activation_after_detach_with_caller_transaction(db, outer, finish):
    db.execute("CREATE TABLE example(x)")
    assert rows(db, "SELECT isa()") == [(0,)]
    db.execute("DETACH DATABASE information_schema")
    db.execute("SAVEPOINT browser" if outer == "savepoint" else "BEGIN")
    db.execute("INSERT INTO main.example VALUES (42)")
    assert rows(db, "SELECT isa() LIMIT 50 OFFSET 0") == [(0,)]
    assert db.in_transaction
    assert rows(db, "SELECT name FROM information_schema.main_schema") == [("example",)]
    db.execute("CREATE TABLE information_schema.caller_change(x)")
    if outer == "savepoint":
        if finish == "rollback":
            db.execute("ROLLBACK TO browser")
        db.execute("RELEASE browser")
    else:
        db.execute(finish)
    assert rows(db, "SELECT * FROM main.example") == ([(42,)] if finish == "commit" else [])
    assert rows(db, "SELECT name FROM information_schema.sqlite_schema ORDER BY name") == (
        [("caller_change",), ("main_schema",)] if finish == "commit" else [("main_schema",)]
    )
    assert rows(db, "SELECT name FROM information_schema.main_schema") == [("example",)]
    assert rows(db, "SELECT isa('NULL')") == [(0,)]
    assert schemas(db) == ["main"]


def test_new_attachment_creation_failure_inside_savepoint(db):
    db.execute("CREATE TABLE example(x)")
    db.execute("SAVEPOINT browser")
    db.execute("INSERT INTO example VALUES (42)")

    def authorizer(op, arg1, arg2, database, source):
        return sqlite3.SQLITE_DENY if op == sqlite3.SQLITE_CREATE_VIEW else sqlite3.SQLITE_OK

    db.set_authorizer(authorizer)
    with pytest.raises(sqlite3.DatabaseError, match="not authorized") as err:
        rows(db, "SELECT isa()")
    assert err.value.sqlite_errorcode == sqlite3.SQLITE_AUTH
    db.set_authorizer(None)
    assert schemas(db) == ["main"]
    assert db.in_transaction
    assert rows(db, "SELECT * FROM example") == [(42,)]
    db.execute("ROLLBACK TO browser")
    db.execute("RELEASE browser")
    assert rows(db, "SELECT * FROM example") == []
