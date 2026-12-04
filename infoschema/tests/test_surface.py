from contextlib import closing
import json
from pathlib import Path
import re
import sqlite3
import subprocess
import sys

import pytest

from contracts import REFERENCES, assert_rows, compare, declarations


INVENTORIES = ("databases", "functions", "collations", "pragmas", "modules", "compile_options")
CATALOGS = ("tables", "views", "indexes", "triggers")
VIEWS = ("main_schema",) + INVENTORIES + CATALOGS + ("stats",)
NAMED_SELECTORS = {
    "main_schema": None, "databases": "database_list", "functions": "function_list",
    "collations": "collation_list", "pragmas": "pragma_list", "modules": "module_list",
    "compile_options": "compile_options", **{name: name for name in (*CATALOGS, "stats")},
}


def companion(name):
    return f"information_schema.{name}"


def test_inventories_on_two_connections(db, open_db):
    peer = open_db()
    db.execute("ATTACH ':memory:' AS aux")
    db.create_collation("LOCAL_SURFACE", lambda a, b: (a > b) - (a < b))
    for arity in (1, 2):
        db.create_function("surface_fn", arity, lambda *args: len(args))
    for handle in (db, peer):
        handle.execute("SELECT isa()")
        for name in INVENTORIES:
            compare(handle, companion(name))
    assert db.execute("SELECT count(*) FROM information_schema.functions WHERE name='surface_fn'").fetchone() == (2,)
    assert peer.execute("SELECT count(*) FROM information_schema.functions WHERE name='surface_fn'").fetchone() == (0,)


def test_catalog_and_inventories_together(catalog):
    catalog.execute("SELECT isa()")
    for name in VIEWS:
        compare(catalog, companion(name))
    counts = [catalog.execute(f"SELECT count(*) FROM {companion(name)}").fetchone()[0] for name in CATALOGS]
    assert counts == [2, 1, 1, 1]


def test_shell_references(build_root):
    cli = build_root / "bin" / ("sqlite3.exe" if sys.platform == "win32" else "sqlite3")
    marker = "__END_REFLECTION_RESULT__"
    lines = [".bail on", "SELECT isa();", f".print {marker}",
             Path(__file__).with_name("catalog.sql").read_text(encoding="utf-8")]
    for name in VIEWS:
        native = REFERENCES[name].rstrip(";")
        lines.extend([f"SELECT 1 FROM ({native}) LIMIT 0;",
                      f"SELECT * FROM {companion(name)};", f".print {marker}",
                      native + ";", f".print {marker}"])
    output = subprocess.run([str(cli), "-batch", "-json", ":memory:"],
                            input="\n".join(lines) + "\n",
                            text=True, capture_output=True, check=True).stdout
    chunks = output.split(marker)[1:]
    assert len(chunks) == 2 * len(VIEWS) + 1 and not chunks[-1].strip()
    for n, name in enumerate(VIEWS):
        actual, native = [json.loads(part.strip() or "[]") for part in chunks[2*n:2*n+2]]
        if native:
            assert list(actual[0]) == list(native[0])
        assert_rows(name, [tuple(v.values()) for v in actual], [tuple(v.values()) for v in native])


def test_complete_surface_on_fresh_handles(omit_autoactivation, open_db):
    retired = {"is__main_sqlite_schema", *("is__" + name for name in VIEWS[1:])}
    assert set(VIEWS) == set(REFERENCES)
    for db in (open_db(), open_db()):
        registered = {name for name, in db.execute("PRAGMA module_list")}
        assert not registered & retired
        assert "pragma_schema" in registered
        for schema in ("main", "temp"):
            assert db.execute(f"SELECT count(*) FROM {schema}.sqlite_schema").fetchone() == (0,)
        for name in sorted(retired):
            with pytest.raises(sqlite3.OperationalError, match=rf"^no such table: {name}$"):
                db.execute(f"SELECT * FROM {name}")
        assert db.execute("SELECT * FROM pragma_schema").fetchall() == []
        db.execute("SELECT isa()")
        for name in VIEWS:
            compare(db, companion(name))


@pytest.mark.parametrize("name", VIEWS)
def test_companion_view_and_backing_table_are_read_only(db, name):
    db.execute("SELECT isa()")
    db.executescript("CREATE TABLE keep(v); INSERT INTO keep VALUES(5);")
    schema_sql = "SELECT * FROM information_schema.sqlite_schema"
    original = db.execute(schema_sql).fetchall()
    helper = "_catalog" if name == "main_schema" else "_" + name
    for target in (companion(name), f"information_schema.{helper}"):
        column = declarations(db, target)[0][0]
        for sql in (f"INSERT INTO {target} DEFAULT VALUES", f'UPDATE {target} SET "{column}"="{column}"',
                    f"DELETE FROM {target}"):
            with pytest.raises(sqlite3.DatabaseError):
                db.execute(sql)
    assert db.execute("SELECT * FROM keep").fetchall() == [(5,)]
    assert db.execute(schema_sql).fetchall() == original
    compare(db, companion(name))


@pytest.mark.parametrize("name", VIEWS)
@pytest.mark.parametrize("trusted", [0, 1], ids=["trust_off", "trust_on"])
def test_stored_reflection(omit_autoactivation, open_db, tmp_path, name, trusted):
    path = tmp_path / "reflection.db"
    selector = NAMED_SELECTORS[name]
    arguments = f"(NULL, '{selector}')" if selector else ""
    ordering = {"functions": " ORDER BY builtin, name, narg", "modules": " ORDER BY name"}
    reflection_sql = "SELECT * FROM reflection_input" + ordering.get(name, "")
    with closing(sqlite3.connect(path)) as setup:
        setup.execute(f"PRAGMA trusted_schema={trusted}")
        setup.execute(f"CREATE VIRTUAL TABLE main.reflection_input USING pragma_schema{arguments}")
        columns = setup.execute("SELECT * FROM reflection_input LIMIT 0").description
        capture_columns = ", ".join(f"c{i}" for i in range(len(columns)))
        setup.executescript(f"""
            CREATE TABLE event(id INTEGER UNIQUE);
            CREATE TABLE captured({capture_columns});
            CREATE VIEW reflected AS {reflection_sql};
            CREATE TRIGGER capture_event AFTER INSERT ON event BEGIN
                INSERT INTO captured {reflection_sql};
            END;
        """)

    db = open_db(path)
    db.execute(f"PRAGMA trusted_schema={trusted}")
    assert [row[1] for row in db.execute("PRAGMA database_list")] == ["main"]
    db.create_function("reader_only_fn", 0, lambda: 1)
    db.execute("SELECT isa()")
    expected = compare(db, companion(name))
    expected_types = [tuple(map(type, row)) for row in expected]
    db.execute("INSERT INTO event VALUES(1)")
    for query in ("SELECT * FROM reflected",
                  "SELECT * FROM captured ORDER BY rowid"):
        actual = db.execute(query).fetchall()
        assert_rows(name, actual, expected)
        assert [tuple(map(type, row)) for row in actual] == expected_types

    if name == "functions":
        assert any(row[0] == "reader_only_fn" for row in expected)
    if name == "tables":
        assert {row[0] for row in expected} == {"event", "captured", "reflection_input"}
    assert db.execute("PRAGMA trusted_schema").fetchone() == (trusted,)


@pytest.mark.parametrize("trusted", [0, 1], ids=["trust_off", "trust_on"])
def test_upgrade_stored_sql(sqlite_runtime, tmp_path, trusted):
    path = tmp_path / "upgrade.db"
    definitions = ("SELECT name, sql FROM main.sqlite_schema "
                   "WHERE name IN ('app_functions', 'capture_functions') ORDER BY name")
    # SQLite stores the SQL text even if its source module is absent on this handle.
    with closing(sqlite3.connect(path)) as setup:
        setup.executescript("""
            CREATE TABLE tables(value TEXT);
            INSERT INTO tables VALUES('application row');
            CREATE TABLE event(id INTEGER);
            CREATE TABLE captured(narg INTEGER);
            CREATE VIEW app_functions AS SELECT narg FROM is__functions WHERE name='abs';
            CREATE TRIGGER capture_functions AFTER INSERT ON event BEGIN
                INSERT INTO captured SELECT narg FROM is__functions WHERE name='abs';
            END;
        """)
        original = setup.execute(definitions).fetchall()
        assert len(original) == 2

    with closing(sqlite3.connect(path)) as upgrade:
        upgrade.execute(f"PRAGMA trusted_schema={trusted}")
        assert upgrade.execute(definitions).fetchall() == original
        for sql in ("SELECT * FROM app_functions", "INSERT INTO event VALUES(1)"):
            with pytest.raises(sqlite3.OperationalError, match=r"no such table: (main\.)?is__functions$"):
                upgrade.execute(sql).fetchall()
        assert upgrade.execute("SELECT * FROM event").fetchall() == []
        upgrade.executescript("""
            BEGIN;
            DROP VIEW app_functions;
            DROP TRIGGER capture_functions;
            CREATE VIRTUAL TABLE main.reflection_functions USING pragma_schema(NULL, 'function_list');
            CREATE VIEW app_functions AS SELECT narg FROM reflection_functions WHERE name='abs';
            CREATE TRIGGER capture_functions AFTER INSERT ON event BEGIN
                INSERT INTO captured SELECT narg FROM reflection_functions WHERE name='abs';
            END;
            COMMIT;
        """)

    with closing(sqlite3.connect(path)) as reader:
        reader.execute(f"PRAGMA trusted_schema={trusted}")
        assert reader.execute("SELECT * FROM app_functions").fetchall() == [(1,)]
        reader.execute("INSERT INTO event VALUES(1)")
        assert reader.execute("SELECT * FROM captured").fetchall() == [(1,)]
        assert reader.execute("SELECT * FROM tables").fetchall() == [("application row",)]
        reader.execute("SELECT isa()")
        assert reader.execute("SELECT name FROM information_schema.tables WHERE name='tables'").fetchall() == [("tables",)]


def test_readme_examples(build_root, tmp_path):
    path = Path(__file__).resolve().parents[2] / "README.md"
    try:
        readme = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        pytest.skip(f"README examples require {path}")
    sql = re.findall(r"^```sql\n(.*?)\n```", readme, re.MULTILINE | re.DOTALL)
    python = re.findall(r"^```python\n(.*?)\n```", readme, re.MULTILINE | re.DOTALL)
    assert sql and len(python) == 1
    cli = build_root / "bin" / ("sqlite3.exe" if sys.platform == "win32" else "sqlite3")
    subprocess.run([str(cli), "-batch", "-bail", ":memory:"], input="\n".join(sql) + "\n",
                   cwd=tmp_path, text=True, capture_output=True, check=True)
    example = subprocess.run([sys.executable, "-I", "-c", python[0]], cwd=tmp_path,
                             text=True, capture_output=True, check=True)
    assert example.stdout.strip() == "[('abs', 1)]"
