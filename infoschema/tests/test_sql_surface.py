"""SQL contracts with expected results independent of the reference views."""

import json
from pathlib import Path
import sqlite3

import pytest


@pytest.fixture(params=["view", "helper"])
def surface(connection, request):
    db = connection(manual=True)
    db.execute("PRAGMA trusted_schema = OFF")
    db.execute("SELECT isa('metadata', '_info')")

    def relation(name):
        if request.param == "view":
            return f"metadata.{name}_info"
        return f"infoschema_{name}"

    return db, relation


def test_connection_inventories(surface):
    db, relation = surface
    db.create_function("coverage_overload", 0, lambda: 0)
    db.create_function("coverage_overload", 2, lambda a, b: a)
    functions = relation("functions")
    assert db.execute(f"SELECT builtin, type, narg FROM {functions} "
                      "WHERE name='coverage_overload'").fetchall() == [
        (0, "s", 0), (0, "s", 2),
    ]

    db.create_collation("COVERAGE_SORT", lambda a, b: (a > b) - (a < b))
    assert db.execute(f"SELECT name FROM {relation('collations')} "
                      "WHERE name='COVERAGE_SORT'").fetchall() == [("COVERAGE_SORT",)]

    options = []
    for option, in db.execute("PRAGMA compile_options"):
        name, sep, value = option.partition("=")
        options.append((name, value if sep else None))
    assert db.execute(f"SELECT * FROM {relation('compile_options')}").fetchall() == sorted(options)

    db.execute("SELECT * FROM pragma_table_xinfo('absent')").fetchall()
    raw = {name for name, in db.execute("PRAGMA module_list")}
    modules = db.execute(f"SELECT name FROM {relation('modules')}").fetchall()
    assert ("infoschema_fkeys",) in modules
    assert modules == sorted((name,) for name in raw if not name.startswith("pragma_"))
    pragmas = db.execute(f"SELECT name FROM {relation('pragmas')}").fetchall()
    assert ("table_xinfo",) in pragmas
    assert pragmas == sorted(db.execute("PRAGMA pragma_list"))


def test_live_attachments(surface, tmp_path):
    db, relation = surface
    sql = f"SELECT seq, name, file FROM {relation('databases')}"
    before = db.execute(sql).fetchall()
    path = tmp_path / "extra file.db"
    db.execute("ATTACH ? AS extra", (str(path),))
    after = db.execute(sql).fetchall()
    assert after[:-1] == before
    seq, name, filename = after[-1]
    assert seq > before[-1][0] and name == "extra"
    assert Path(filename).samefile(path)
    db.execute("DETACH extra")
    assert db.execute(sql).fetchall() == before


def test_stats_values_types_and_live_counts(surface):
    db, relation = surface
    stats = relation("stats")

    def values():
        rows = db.execute(f"SELECT name, value, typeof(value) FROM {stats}").fetchall()
        assert len(rows) == len({row[0] for row in rows})
        return {name: (value, kind) for name, value, kind in rows}

    before = values()
    version, source_id = db.execute("SELECT sqlite_version(), sqlite_source_id()").fetchone()
    assert before["sqlite_version"] == (version, "text")
    assert before["source_id"] == (source_id, "text")
    assert before["journal_mode"] == ("memory", "text")
    assert {"tables", "indexes", "views", "triggers"}.isdisjoint(before)
    db.executescript("""
        PRAGMA application_id = 1234;
        PRAGMA user_version = 57;
        CREATE TABLE t(x);
        CREATE INDEX ix ON t(x);
        CREATE VIEW v AS SELECT x FROM t;
        CREATE TRIGGER tr AFTER INSERT ON t BEGIN SELECT 1; END;
        ATTACH ':memory:' AS extra;
        CREATE TABLE extra.other(y);
    """)
    db.create_function("coverage_overload", 1, str)
    db.create_function("coverage_overload", 2, lambda a, b: a)
    after = values()
    assert after["application_id"] == (1234, "integer")
    assert after["user_version"] == (57, "integer")
    assert after["schema_version"] == (db.execute("PRAGMA main.schema_version").fetchone()[0], "integer")
    for name in ("tables", "indexes", "views", "triggers"):
        assert after[name] == (1, "integer")
    for name in ("functions_distinct", "databases"):
        assert after[name] == (before[name][0] + 1, "integer")
    db.execute("DROP TRIGGER tr")
    assert "triggers" not in values()


def test_catalog_kinds_and_columns(surface):
    db, relation = surface
    db.executescript("""
        CREATE TABLE parent(id INTEGER PRIMARY KEY AUTOINCREMENT);
        CREATE TABLE entry(id INTEGER PRIMARY KEY, label TEXT DEFAULT 'x',
                           v INTEGER AS (id + 1), s INTEGER AS (id + 2) STORED) WITHOUT ROWID, STRICT;
        CREATE TABLE sqliteXordinary(x);
        CREATE VIRTUAL TABLE search USING fts5(body);
        CREATE VIEW labels AS SELECT label FROM entry;
        CREATE TRIGGER del INSTEAD OF DELETE ON labels BEGIN DELETE FROM entry; END;
        CREATE TEMP TABLE excluded(t);
        ATTACH ':memory:' AS extra;
        CREATE TABLE extra.excluded(t);
        CREATE TABLE extra.entry(unrelated);
    """)
    tables = relation("tables")
    all_tables = dict(db.execute(f"SELECT tbl_name, type FROM {tables}"))
    assert all_tables["entry"] == "table"
    assert all_tables["search"] == "virtual"
    assert all_tables["search_data"] == "shadow"
    assert "excluded" not in all_tables and "labels" not in all_tables
    assert "sqliteXordinary" in all_tables and "sqlite_sequence" in all_tables
    filtered = dict(db.execute(f"SELECT tbl_name, type FROM {relation('tables_nosqlite')}"))
    assert filtered == {k: v for k, v in all_tables.items() if not k.startswith("sqlite_")}
    assert db.execute(f"SELECT ncol, wr, strict FROM {tables} WHERE tbl_name='entry'").fetchall() == [(4, 1, 1)]
    columns = relation("tables_columns")
    assert db.execute(f"""SELECT cid, name, type, "notnull", dflt_value, pk, hidden
                          FROM {columns} WHERE tbl_name='entry' ORDER BY cid""").fetchall() == [
        (0, "id", "INTEGER", 1, None, 1, "normal"),
        (1, "label", "TEXT", 0, "'x'", 0, "normal"),
        (2, "v", "INTEGER", 0, None, 0, "dynamic"),
        (3, "s", "INTEGER", 0, None, 0, "stored"),
    ]
    assert db.execute(f"SELECT name FROM {columns} WHERE tbl_name='search' AND hidden='hidden' "
                      "ORDER BY cid").fetchall() == [("search",), ("rank",)]
    assert db.execute(f"SELECT tbl_name, type, ncol, wr, strict FROM {relation('views')}").fetchall() == [
        ("labels", "view", 1, None, None),
    ]
    assert db.execute(f"SELECT * FROM {relation('views_columns')}").fetchall() == [
        ("labels", 0, "label", "TEXT", None, None, None, None),
    ]
    trigger = ("del", "labels", "CREATE TRIGGER del INSTEAD OF DELETE ON labels BEGIN DELETE FROM entry; END")
    assert db.execute(f"SELECT * FROM {relation('triggers')}").fetchall() == [trigger]
    catalog = relation("main_schema")
    assert db.execute(f"SELECT * FROM {catalog} WHERE type='trigger'").fetchall() == [("trigger", *trigger)]
    assert db.execute(f"SELECT name FROM {catalog} WHERE name='excluded'").fetchall() == []


def test_index_metadata(surface):
    db, relation = surface
    db.executescript("""
        CREATE TABLE item(z TEXT UNIQUE, a TEXT);
        CREATE UNIQUE INDEX sqliteXexplicit ON item(z COLLATE NOCASE DESC, lower(a), a DESC) WHERE a IS NOT NULL;
    """)
    indexes = relation("indexes")
    sql = f'SELECT name, "unique", origin, partial, columns, "desc", coll, sql FROM {indexes}'
    explicit, automatic = db.execute(sql).fetchall()
    assert explicit[:4] == ("sqliteXexplicit", 1, "c", 1)
    assert [json.loads(v) for v in explicit[4:7]] == [
        ["z", None, "a"], [1, 0, 1], ["NOCASE", "BINARY", "BINARY"],
    ]
    assert explicit[7].endswith("WHERE a IS NOT NULL")
    assert automatic[:4] == ("sqlite_autoindex_item_1", 1, "u", 0)
    assert json.loads(automatic[4]) == ["z"] and automatic[7] is None
    assert db.execute(f"SELECT name FROM {relation('indexes_nosqlite')}").fetchall() == [("sqliteXexplicit",)]


def test_foreign_keys_and_candidate_indexes(surface):
    db, relation = surface
    db.executescript("""
        CREATE TABLE parent(z, a, PRIMARY KEY(z, a));
        CREATE TABLE owner(id INTEGER PRIMARY KEY);
        CREATE TABLE child(z, a, owner_id REFERENCES owner, extra,
            FOREIGN KEY (z, a) REFERENCES parent(z, a) ON UPDATE CASCADE ON DELETE RESTRICT);
        CREATE INDEX exact ON child(z, a);
        CREATE INDEX wider ON child(z, a, extra);
        CREATE INDEX backwards ON child(a, z);
        CREATE INDEX short ON child(z);
        CREATE INDEX wrong_last ON child(z, extra);
        CREATE INDEX other_table ON parent(z, a);
    """)
    keys = db.execute(f"SELECT src_table, src_cols, dst_table, dst_cols, on_update, on_delete, fk_id "
                      f"FROM {relation('fkeys')}").fetchall()
    assert len({k[-1] for k in keys}) == 2
    assert [(src, json.loads(cols), dst, json.loads(target), upd, delete)
            for src, cols, dst, target, upd, delete, _ in keys] == [
        ("child", ["owner_id"], "owner", [None], "NO ACTION", "NO ACTION"),
        ("child", ["z", "a"], "parent", ["z", "a"], "CASCADE", "RESTRICT"),
    ]
    candidates = db.execute(f"SELECT * FROM {relation('fkey_src_indexes')}").fetchall()
    assert [(src, json.loads(cols), ix, json.loads(ic) if ic else None)
            for src, cols, ix, ic in candidates] == [
        ("child", ["owner_id"], None, None),
        ("child", ["z", "a"], "exact", ["z", "a"]),
        ("child", ["z", "a"], "wider", ["z", "a", "extra"]),
    ]


def test_stored_view_join_and_write_rejection(surface):
    db, relation = surface
    db.execute('CREATE TABLE "two words"("select" INTEGER)')
    db.execute(f"""CREATE TEMP VIEW catalog_columns AS
                   SELECT t.tbl_name, c.name FROM {relation('tables')} AS t
                   JOIN {relation('tables_columns')} AS c USING (tbl_name)""")
    assert db.execute('SELECT name FROM catalog_columns WHERE tbl_name=?', ("two words",)).fetchall() == [("select",)]
    with pytest.raises(sqlite3.OperationalError, match="modify|modified|read.only"):
        db.execute(f"DELETE FROM {relation('tables')}")
    assert db.execute('SELECT name FROM catalog_columns').fetchall() == [("select",)]


def test_helper_rowids_are_per_scan(connection):
    db = connection()
    sql = "SELECT rowid, name FROM infoschema_pragmas"
    first = db.execute(sql)
    assert first.fetchone()[0] == 1
    complete = db.execute(sql).fetchall()
    assert [rowid for rowid, _ in complete] == list(range(1, len(complete) + 1))
    assert first.fetchall() == complete[1:]


def test_broken_view_scan_can_be_retried(surface):
    db, relation = surface
    db.execute("CREATE VIEW broken AS SELECT x FROM missing")
    sql = f"SELECT name FROM {relation('views_columns')} WHERE tbl_name='broken'"
    with pytest.raises(sqlite3.OperationalError, match="no such table"):
        db.execute(sql).fetchall()
    db.execute("CREATE TABLE missing(x)")
    assert db.execute(sql).fetchall() == [("x",)]


def test_empty_main_catalog(surface):
    db, relation = surface
    db.executescript("CREATE TEMP TABLE temp_only(x); ATTACH ':memory:' AS other; "
                     "CREATE TABLE other.attached_only(y)")
    for name in (
        "main_schema", "tables", "tables_nosqlite", "tables_columns", "views",
        "views_columns", "triggers", "indexes", "indexes_nosqlite", "fkeys", "fkey_src_indexes",
    ):
        assert db.execute(f"SELECT * FROM {relation(name)}").fetchall() == [], name


def test_foreign_keys_with_the_same_destination(surface):
    db, relation = surface
    db.executescript("""
        CREATE TABLE parent(id INTEGER PRIMARY KEY);
        CREATE TABLE child(author REFERENCES parent(id) ON DELETE CASCADE,
                           editor REFERENCES parent(id) ON DELETE SET NULL);
    """)
    result = db.execute(f"SELECT src_cols, dst_cols, fk_id, on_delete FROM {relation('fkeys')}")
    rows = [(json.loads(src)[0], json.loads(dst), ident, action) for src, dst, ident, action in result]
    assert len({ident for _, _, ident, _ in rows}) == 2
    assert sorted((src, dst, action) for src, dst, _, action in rows) == [
        ("author", ["id"], "CASCADE"), ("editor", ["id"], "SET NULL"),
    ]


@pytest.mark.parametrize("inventory,projection,expected", [
    ("tables_columns", "name", [("a",)]),
    ("views_columns", "name", [("main_alias",)]),
    ("indexes", "name", [("ix_main",)]),
    ("indexes_nosqlite", "name", [("ix_main",)]),
    ("fkeys", "src_table, dst_table", [("child", "parent")]),
    ("fkey_src_indexes", "candidate_index", [("ix_main",)]),
])
@pytest.mark.xfail(strict=True, raises=AssertionError,
                   reason="Issue #24: unqualified PRAGMA lookups pick the same-named TEMP object")
def test_temp_shadow_preserves_main_metadata(surface, inventory, projection, expected):
    db, relation = surface
    db.executescript("""
        CREATE TABLE parent(id INTEGER PRIMARY KEY);
        CREATE TABLE child(a REFERENCES parent);
        CREATE INDEX ix_main ON child(a);
        CREATE VIEW display AS SELECT a AS main_alias FROM main.child;
        CREATE TEMP TABLE child(temp_col);
        CREATE INDEX temp.ix_temp ON child(temp_col);
        CREATE TEMP VIEW display AS SELECT temp_col FROM temp.child;
    """)
    where = " WHERE tbl_name='child'" if inventory == "tables_columns" else ""
    actual = db.execute(f"SELECT {projection} FROM {relation(inventory)}{where}").fetchall()
    assert actual == expected


@pytest.mark.parametrize("inventory", ["indexes", "indexes_nosqlite"])
@pytest.mark.xfail(strict=True, raises=AssertionError,
                   reason="Issue #24: index_xinfo resolves a same-named TEMP index")
def test_temp_index_shadow_with_different_table_names(surface, inventory):
    db, relation = surface
    db.executescript("""
        CREATE TABLE child(a);
        CREATE INDEX ix ON child(a DESC);
        CREATE TEMP TABLE other(z);
        CREATE INDEX temp.ix ON other(z);
    """)
    row = db.execute(f'SELECT columns, "desc" FROM {relation(inventory)} '
                     "WHERE tbl_name='child' AND name='ix'").fetchone()
    assert row == ('["a"]', '[1]')
