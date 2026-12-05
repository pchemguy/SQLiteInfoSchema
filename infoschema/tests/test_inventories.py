from collections import Counter
import sqlite3

import pytest

from contracts import NATIVE_INVENTORIES, compare, declarations, native_inventory, rows


def test_database_list(omit_autoactivation, db):
    db.execute("SELECT isa()")
    assert declarations(db, "information_schema.~databases") == [(c, "", 0) for c in ("seq", "name", "file")]
    assert compare(db, "information_schema.databases") == [(0, "main", ""), (2, "information_schema", "")]


def test_temp_and_attachment_are_connection_local(omit_autoactivation, db, open_db, tmp_path):
    db.execute("SELECT isa()")
    peer = open_db()
    peer.execute("SELECT isa()")
    path = tmp_path / "attached.sqlite"
    db.execute("CREATE TEMP TABLE scratch(value)")
    db.execute("ATTACH ? AS aux", (str(path),))
    assert compare(db, "information_schema.databases") == [(0, "main", ""), (1, "temp", ""), (2, "information_schema", ""), (3, "aux", str(path))]
    assert compare(peer, "information_schema.databases") == [(0, "main", ""), (2, "information_schema", "")]
    db.execute("DETACH aux")
    assert compare(db, "information_schema.databases") == [(0, "main", ""), (1, "temp", ""), (2, "information_schema", "")]
    assert compare(peer, "information_schema.databases") == [(0, "main", ""), (2, "information_schema", "")]


def test_named_native_database_inventory(omit_autoactivation, db, open_db, tmp_path):
    peer = open_db()
    for handle in (db, peer):
        handle.execute("CREATE VIRTUAL TABLE main.db_inventory USING infoschema_helper(NULL, 'database_list')")
        assert declarations(handle, "db_inventory") == [
            (column, "", 0) for column in ("seq", "name", "file")
        ]

    db.execute("CREATE TEMP TABLE scratch(value)")
    db.execute("ATTACH ? AS aux", (str(tmp_path / "attached.sqlite"),))
    for handle in (db, peer):
        registry = rows(handle, "PRAGMA module_list")
        expected = rows(handle, "PRAGMA database_list")
        assert rows(handle, "SELECT seq, name, file FROM main.db_inventory") == expected
        assert rows(handle, "PRAGMA module_list") == registry
    assert rows(db, "SELECT name FROM main.db_inventory") == [("main",), ("temp",), ("aux",)]
    assert rows(peer, "SELECT name FROM main.db_inventory") == [("main",)]

    def authorizer(action, subject, argument, database, source):
        if action == sqlite3.SQLITE_PRAGMA and subject == "database_list":
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK

    db.set_authorizer(authorizer)
    with pytest.raises(sqlite3.DatabaseError) as error:
        rows(db, "SELECT * FROM main.db_inventory")
    assert error.value.sqlite_errorcode == sqlite3.SQLITE_AUTH
    db.set_authorizer(None)
    db.execute("DETACH aux")
    assert rows(db, "SELECT * FROM main.db_inventory") == rows(db, "PRAGMA database_list")


def test_collations_and_pragmas(db, open_db):
    db.execute("SELECT isa()")
    peer = open_db()
    peer.execute("SELECT isa()")
    db.create_collation("LOCAL_SORT", lambda a, b: (a > b) - (a < b))
    assert declarations(db, "information_schema.~collations") == [("seq", "", 0), ("name", "", 0)]
    assert declarations(db, "information_schema.~pragmas") == [("name", "", 0)]
    assert "LOCAL_SORT" in dict(compare(db, "information_schema.collations")).values()
    assert "LOCAL_SORT" not in dict(compare(peer, "information_schema.collations")).values()
    for handle in (db, peer):
        assert ("database_list",) in compare(handle, "information_schema.pragmas")


def test_module_registry(db):
    db.execute("SELECT isa()")
    assert declarations(db, "information_schema.~modules") == [("name", "TEXT", 0)]
    compare(db, "information_schema.modules")


def test_default_modules_view_matches_the_stats_count(db):
    db.execute("SELECT isa()").fetchone()
    count = rows(db, "SELECT value FROM information_schema.stats WHERE name='modules'")
    native = sorted(rows(db, "PRAGMA module_list"))
    expected = [(name,) for name, in native if not name.startswith("pragma_")]
    assert rows(db, "SELECT * FROM information_schema.modules") == expected
    assert count == [(len(expected),)]


@pytest.mark.parametrize("name,columns", [
    ("collations", ("seq", "name")),
    ("compile_options", ("name", "value")),
    ("functions", ("name", "builtin", "type", "enc", "narg", "flags")),
    ("pragmas", ("name",)),
])
def test_named_native_inventory(omit_autoactivation, db, name, columns):
    pragma, _ = NATIVE_INVENTORIES[name]
    registry = rows(db, "PRAGMA module_list")
    db.execute(f"CREATE VIRTUAL TABLE temp.inventory USING infoschema_helper(NULL, '{pragma}')")
    expected = native_inventory(db, name)
    cursor = db.execute("SELECT * FROM temp.inventory")
    assert tuple(field[0] for field in cursor.description) == columns
    assert Counter(cursor.fetchall()) == Counter(expected)
    assert rows(db, "PRAGMA module_list") == registry
    assert declarations(db, "inventory") == [(column, "", 0) for column in columns]

    def authorizer(action, subject, argument, database, source):
        if action == sqlite3.SQLITE_PRAGMA and subject == pragma:
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK

    db.set_authorizer(authorizer)
    with pytest.raises(sqlite3.DatabaseError) as error:
        rows(db, "SELECT * FROM temp.inventory")
    assert error.value.sqlite_errorcode == sqlite3.SQLITE_AUTH
    db.set_authorizer(None)
    assert Counter(rows(db, "SELECT * FROM temp.inventory")) == Counter(expected)


def test_real_compile_options(db):
    db.execute("SELECT isa()")
    assert declarations(db, "information_schema.~compile_options") == [("name", "", 0), ("value", "", 0)]
    raw = [r[0] for r in db.execute("PRAGMA compile_options")]
    expected = sorted((text.partition("=")[0], text.partition("=")[2]) for text in raw)
    assert compare(db, "information_schema.compile_options") == expected
    assert db.execute("SELECT DISTINCT typeof(name),typeof(value) FROM information_schema.compile_options").fetchall() == [("text", "text")]


def test_compile_options_ignore_same_named_temp_table(db):
    db.execute("SELECT isa()")
    # Native PRAGMA scans are independent of SQL objects with the wrapper's name.
    db.execute("CREATE TEMP TABLE pragma_compile_options(compile_options TEXT)")
    db.executemany("INSERT INTO pragma_compile_options VALUES(?)", [
        ("FLAG",), ("EMPTY=",), ("OPT=a=b",), ('QUOTED="a=b"',), ("MULTI===x",),
    ])
    assert rows(db, "SELECT * FROM information_schema.compile_options") == native_inventory(db, "compile_options")
