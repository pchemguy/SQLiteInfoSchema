import sqlite3

import pytest

from contracts import compare, declarations, rows


def test_connection_functions_and_affinity(db, open_db):
    peer = open_db()
    for narg in (1, 2):
        db.create_function("local_overload", narg, lambda *args: len(args))
    for handle in (db, peer):
        compare(handle, "funcs")
        assert declarations(handle, "funcs") == [
            (name, "", 0) for name in ("name", "builtin", "type", "enc", "narg", "flags")
        ]
    assert rows(db, "SELECT narg FROM funcs WHERE name='local_overload'") == [(1,), (2,)]
    assert rows(peer, "SELECT narg FROM funcs WHERE name='local_overload'") == []
    assert rows(db, "SELECT typeof(narg) FROM funcs WHERE name='local_overload' AND narg=1") == [("integer",)]
    assert rows(db, "SELECT name FROM funcs WHERE name='local_overload' AND narg='1'") == []


@pytest.mark.parametrize("sql", [
    "SELECT name, count(*) FROM {table} GROUP BY name ORDER BY count(*) DESC,name LIMIT 5",
    "SELECT a.narg,b.narg FROM {table} a JOIN {table} b ON a.name=b.name "
    "WHERE a.name='round' ORDER BY a.narg DESC,b.narg",
    "SELECT name,narg,typeof(flags) FROM {table} WHERE builtin=1 AND narg>=2 "
    "ORDER BY name DESC,narg DESC,flags LIMIT 7",
])
def test_relational_operations(db, sql):
    assert rows(db, sql.format(table="funcs")) == rows(db, sql.format(table="pragma_function_list"))


@pytest.mark.parametrize("statement", [
    "SELECT * FROM funcs(1)",
    "INSERT INTO funcs(name) VALUES('changed')",
    "UPDATE funcs SET name='changed'",
    "DELETE FROM funcs",
    "CREATE VIRTUAL TABLE alias USING funcs",
])
def test_rejected_operation_preserves_data_and_schema(db, statement):
    db.execute("CREATE TABLE keep(value)")
    db.execute("INSERT INTO keep VALUES(17)")
    catalog = rows(db, "SELECT * FROM main.sqlite_schema")
    before = rows(db, "SELECT * FROM funcs")
    with pytest.raises(sqlite3.DatabaseError):
        db.execute(statement)
    assert rows(db, "SELECT * FROM main.sqlite_schema") == catalog
    assert rows(db, "SELECT * FROM keep") == [(17,)]
    assert rows(db, "SELECT * FROM funcs") == before


def test_stored_name_resolves_normally(db):
    db.execute("CREATE TABLE funcs(label TEXT)")
    db.execute("INSERT INTO funcs VALUES('stored')")
    assert rows(db, "SELECT * FROM funcs") == [("stored",)]
    db.execute("DROP TABLE funcs")
    compare(db, "funcs")
