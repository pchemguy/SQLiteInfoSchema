from contextlib import closing
import json
from pathlib import Path
import re
import sqlite3
import subprocess
import sys

import pytest

from contracts import REFERENCES, assert_rows, compare, declarations


INVENTORIES = ("is__databases", "is__functions", "is__collations", "is__pragmas", "is__modules", "is__compile_options")
CATALOGS = ("is__tables", "is__views", "is__indexes", "is__triggers")
SHORTCUTS = ("is__main_sqlite_schema",) + INVENTORIES + CATALOGS + ("is__stats",)


PREVIOUS_SHORTCUTS = {
    "main_sqlite_schema": "is__main_sqlite_schema",
    "is_databases": "is__databases",
    "is_funcs": "is__functions",
    "is_colls": "is__collations",
    "is_pragmas": "is__pragmas",
    "is_mods": "is__modules",
    "is_comps": "is__compile_options",
    "is_tables": "is__tables",
    "is_views": "is__views",
    "is_indexes": "is__indexes",
    "is_triggers": "is__triggers",
    "is_stats": "is__stats",
}


def test_inventories_on_two_connections(db, open_db):
    peer = open_db()
    db.execute("ATTACH ':memory:' AS aux")
    db.create_collation("LOCAL_SURFACE", lambda a, b: (a > b) - (a < b))
    for arity in (1, 2):
        db.create_function("surface_fn", arity, lambda *args: len(args))
    for handle in (db, peer):
        for name in INVENTORIES:
            compare(handle, name)
    assert db.execute("SELECT count(*) FROM is__functions WHERE name='surface_fn'").fetchone() == (2,)
    assert peer.execute("SELECT count(*) FROM is__functions WHERE name='surface_fn'").fetchone() == (0,)


def test_catalog_and_inventories_together(catalog):
    for name in SHORTCUTS:
        compare(catalog, name)
    counts = [catalog.execute(f"SELECT count(*) FROM {name}").fetchone()[0] for name in CATALOGS]
    assert counts == [2, 1, 1, 1]


def test_shell_references(build_root):
    # Each pair shares the same shell handle, transaction and module registry.
    cli = build_root / "bin" / ("sqlite3.exe" if sys.platform == "win32" else "sqlite3")
    lines = [".bail on", Path(__file__).with_name("catalog.sql").read_text(encoding="utf-8")]
    marker = "__END_SHORTCUT_RESULT__"
    for name in SHORTCUTS:
        native = REFERENCES[name].rstrip(";")
        lines.extend([f"SELECT 1 FROM ({native}) LIMIT 0;",
                      f"SELECT * FROM {name};", f".print {marker}",
                      native + ";", f".print {marker}"])
    output = subprocess.run([str(cli), "-batch", "-json", ":memory:"],
                            input="\n".join(lines) + "\n", text=True,
                            capture_output=True, check=True).stdout
    chunks = output.split(marker)
    assert len(chunks) == 2 * len(SHORTCUTS) + 1 and not chunks[-1].strip()
    for n, name in enumerate(SHORTCUTS):
        actual, native = [json.loads(part.strip() or "[]") for part in chunks[2*n:2*n+2]]
        if native:
            assert list(actual[0]) == list(native[0])
        assert_rows(name, [tuple(v.values()) for v in actual], [tuple(v.values()) for v in native])


def test_complete_surface_on_fresh_handles(omit_autoactivation, open_db):
    expected = set(PREVIOUS_SHORTCUTS.values())
    absent = (set(PREVIOUS_SHORTCUTS) | {name.removeprefix("is_") for name in PREVIOUS_SHORTCUTS}
              | {"is_main_sqlite_schema"})
    assert expected == set(SHORTCUTS) == set(REFERENCES)
    for db in (open_db(), open_db()):
        registered = {name for name, in db.execute("SELECT name FROM pragma_module_list")}
        assert registered & (expected | absent) == expected
        for schema in ("main", "temp"):
            assert db.execute(f"SELECT count(*) FROM {schema}.sqlite_schema").fetchone() == (0,)
        for name in sorted(absent):
            with pytest.raises(sqlite3.OperationalError, match=rf"^no such table: {name}$"):
                db.execute(f"SELECT * FROM {name}")
        for name in SHORTCUTS:
            direct = compare(db, name)
            assert_rows(name, db.execute(f"SELECT * FROM {name}()").fetchall(), direct)


@pytest.mark.parametrize("name", SHORTCUTS)
def test_every_shortcut_is_eponymous_only_and_read_only(db, name):
    db.executescript("CREATE TABLE keep(v); INSERT INTO keep VALUES(5);")
    original = db.execute("SELECT * FROM main.sqlite_schema").fetchall()
    col = declarations(db, name)[0][0]
    for sql in [f"SELECT * FROM {name}(1)", f"INSERT INTO {name} DEFAULT VALUES",
                f'UPDATE {name} SET "{col}"="{col}"', f"DELETE FROM {name}",
                f"CREATE VIRTUAL TABLE rejected USING {name}"]:
        with pytest.raises(sqlite3.DatabaseError):
            db.execute(sql)
    assert db.execute("SELECT * FROM keep").fetchall() == [(5,)]
    assert db.execute("SELECT * FROM main.sqlite_schema").fetchall() == original
    compare(db, name)


@pytest.mark.parametrize("name", SHORTCUTS)
@pytest.mark.parametrize("trusted", [0, 1], ids=["trust_off", "trust_on"])
def test_stored_reflection(omit_autoactivation, open_db, tmp_path, name, trusted):
    path = tmp_path / "reflection.db"
    with closing(sqlite3.connect(path)) as setup:
        setup.execute(f"PRAGMA trusted_schema={trusted}")
        columns = setup.execute(f"SELECT * FROM {name} LIMIT 0").description
        capture_columns = ", ".join(f"c{i}" for i in range(len(columns)))
        setup.executescript(f"""
            CREATE TABLE event(id INTEGER UNIQUE);
            CREATE TABLE captured({capture_columns});
            CREATE VIEW reflected AS SELECT * FROM {name};
            CREATE TRIGGER capture_event AFTER INSERT ON event BEGIN
                INSERT INTO captured SELECT * FROM {name};
            END;
        """)

    db = open_db(path)
    db.execute(f"PRAGMA trusted_schema={trusted}")
    assert [row[1] for row in db.execute("PRAGMA database_list")] == ["main"]
    db.create_function("reader_only_fn", 0, lambda: 1)
    db.execute("ATTACH ':memory:' AS info_schema")
    db.execute("CREATE TABLE info_schema.companion_only(value)")
    db.execute(f"CREATE VIEW info_schema.companion AS SELECT * FROM {name}")

    expected = compare(db, name)
    expected_types = [tuple(map(type, row)) for row in expected]
    db.execute("INSERT INTO event VALUES(1)")
    for query in ("SELECT * FROM reflected", "SELECT * FROM info_schema.companion",
                  "SELECT * FROM captured ORDER BY rowid"):
        actual = db.execute(query).fetchall()
        assert_rows(name, actual, expected)
        assert [tuple(map(type, row)) for row in actual] == expected_types

    if name == "is__functions":
        assert any(row[0] == "reader_only_fn" for row in expected)
    if name == "is__tables":
        assert {row[0] for row in expected} == {"event", "captured"}
    assert db.execute("PRAGMA trusted_schema").fetchone() == (trusted,)


def test_previous_shortcut_views_can_be_migrated(db):
    db.execute("PRAGMA trusted_schema=OFF")
    for previous, current in PREVIOUS_SHORTCUTS.items():
        db.execute(f"CREATE VIEW stored_inventory AS SELECT * FROM {previous}")
        with pytest.raises(sqlite3.OperationalError, match=rf"no such table: (main\.)?{previous}$"):
            db.execute("SELECT * FROM stored_inventory")
        db.execute("DROP VIEW stored_inventory")
        db.execute(f"CREATE VIEW stored_inventory AS SELECT * FROM {current}")
        expected = compare(db, current)
        assert_rows(current, db.execute("SELECT * FROM stored_inventory").fetchall(), expected)
        db.execute("DROP VIEW stored_inventory")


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
            CREATE VIEW app_functions AS SELECT narg FROM funcs WHERE name='abs';
            CREATE TRIGGER capture_functions AFTER INSERT ON event BEGIN
                INSERT INTO captured SELECT narg FROM funcs WHERE name='abs';
            END;
        """)
        original = setup.execute(definitions).fetchall()
        assert len(original) == 2

    with closing(sqlite3.connect(path)) as upgrade:
        upgrade.execute(f"PRAGMA trusted_schema={trusted}")
        assert upgrade.execute(definitions).fetchall() == original
        for sql in ("SELECT * FROM app_functions", "INSERT INTO event VALUES(1)"):
            with pytest.raises(sqlite3.OperationalError, match=r"no such table: (main\.)?funcs$"):
                upgrade.execute(sql).fetchall()
        assert upgrade.execute("SELECT * FROM event").fetchall() == []
        upgrade.executescript("""
            BEGIN;
            DROP VIEW app_functions;
            DROP TRIGGER capture_functions;
            CREATE VIEW app_functions AS SELECT narg FROM is__functions WHERE name='abs';
            CREATE TRIGGER capture_functions AFTER INSERT ON event BEGIN
                INSERT INTO captured SELECT narg FROM is__functions WHERE name='abs';
            END;
            COMMIT;
        """)

    with closing(sqlite3.connect(path)) as reader:
        reader.execute(f"PRAGMA trusted_schema={trusted}")
        assert reader.execute("SELECT * FROM app_functions").fetchall() == [(1,)]
        reader.execute("INSERT INTO event VALUES(1)")
        assert reader.execute("SELECT * FROM captured").fetchall() == [(1,)]
        assert reader.execute("SELECT * FROM tables").fetchall() == [("application row",)]
        assert reader.execute("SELECT name FROM is__tables WHERE name='tables'").fetchall() == [("tables",)]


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
