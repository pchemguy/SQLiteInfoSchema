from collections import Counter
from itertools import groupby
from operator import itemgetter
from pathlib import Path
import re
import sqlite3

import pytest


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "docs/ai-logs/reflection/info_schema_fixed_sqlite.sql"


INVENTORIES = (
    "collations", "compile_options", "functions", "modules", "pragmas", "databases",
    "main_schema", "stats", "tables", "tables_nosqlite", "tables_columns", "views",
    "views_columns", "triggers", "indexes", "indexes_nosqlite", "fkeys", "fkey_src_indexes",
)


PARTIAL_ORDER = {
    "compile_options": ("name",),
    "functions": ("builtin", "name", "narg"),
    "fkeys": ("src_table", "dst_table"),
    "fkey_src_indexes": ("src_table", "candidate_index", "src_cols"),
}


def ordered_groups(rows, key):
    """Preserve ORDER BY groups and multiplicities while allowing ties to move."""
    return [(value, Counter(group)) for value, group in groupby(rows, key)]


@pytest.mark.parametrize("name", INVENTORIES)
@pytest.mark.parametrize("trusted", [0, 1])
def test_reference_queries(connection, trusted, name, optional_views):
    db = connection(manual=True)
    db.executescript((HERE / "schema.sql").read_text())
    db.execute("ATTACH ':memory:' AS extra")
    db.create_function("app_function", 2, lambda x, y: x)
    db.create_collation("APP_COLLATION", lambda x, y: (x > y) - (x < y))
    db.execute("SELECT isa('meta', '_info')")
    db.execute(f"PRAGMA trusted_schema = {trusted}")
    db.execute("CREATE INDEX expression_idx ON pictures(lower(name) DESC)")
    # Keep the canonical views outside main so the test catalog stays unchanged.
    reference_sql = re.sub(r"main\.(\w+__demo)\b", r"temp.\1", SOURCE.read_text())
    db.executescript(reference_sql)
    names = [name.removesuffix("__demo") for name, in db.execute(
        "SELECT name FROM temp.sqlite_schema WHERE type='view'"
    )]
    assert set(names) == set(INVENTORIES)
    installed = {row[0] for row in db.execute("SELECT name FROM meta.sqlite_schema")}
    expected_views = {inventory + "_info" for inventory in names}
    expected_views.update(view + "_info" for view in optional_views)
    assert installed == expected_views
    expected = db.execute(f"SELECT * FROM temp.{name}__demo")
    columns = [c[0] for c in expected.description]
    rows = expected.fetchall()
    for relation in (f"meta.{name}_info", f"infoschema_{name}"):
        actual = db.execute(f"SELECT * FROM {relation}")
        assert [c[0] for c in actual.description] == columns, relation
        actual_rows = actual.fetchall()
        if name == "stats" and "environ" in optional_views:
            # Stock SQLite has no path scalar. Check the extra row separately.
            path, = db.execute("SELECT infoschema_sqlite_path()").fetchone()
            assert actual_rows.pop(1) == ("sqlite_path", path)
        if name in {"tables_columns", "views_columns"}:
            # The reference SQL leaves the row order unspecified.
            assert Counter(actual_rows) == Counter(rows), relation
        elif name in PARTIAL_ORDER:
            key = itemgetter(*(columns.index(column) for column in PARTIAL_ORDER[name]))
            assert ordered_groups(actual_rows, key) == ordered_groups(rows, key), relation
        else:
            assert actual_rows == rows, relation



def test_dependent_scans_follow_connection_and_reactivation(connection):
    first = connection(manual=True)
    second = connection(manual=True)
    for db, schema, table in [(first, "meta__demo", "foo"), (second, "other", "bar")]:
        db.execute(f"CREATE TABLE {table}(n INTEGER REFERENCES {table})")
        db.execute(f"CREATE INDEX idx ON {table}(n)")
        db.execute("SELECT isa(?, 'ABC123')", (schema,))
    for db, table in [(first, "foo"), (second, "bar")]:
        assert db.execute("SELECT src_table, candidate_index FROM infoschema_fkey_src_indexes").fetchall() == [(table, "idx")]
    first.execute("DETACH meta__demo")
    first.execute("SELECT isa('fresh', '9')")
    assert first.execute("SELECT src_table, candidate_index FROM fresh.fkey_src_indexes9").fetchall() == [("foo", "idx")]
    first.execute("BEGIN")
    first.execute("CREATE TABLE tx(n)")
    assert first.execute("SELECT tbl_name FROM fresh.tables_columns9 WHERE tbl_name='tx'").fetchall() == [("tx",)]
    first.rollback()
    assert first.execute("SELECT tbl_name FROM fresh.tables_columns9 WHERE tbl_name='tx'").fetchall() == []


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


def test_partial_activation_retry(connection, optional_views):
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
    assert db.execute("SELECT count(*) FROM meta.sqlite_schema").fetchone() == (18 + len(optional_views),)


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
