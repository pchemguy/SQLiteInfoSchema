import json
from pathlib import Path
import re
import sqlite3
import subprocess
import sys

import pytest

from contracts import REFERENCES, assert_rows, compare, declarations


INVENTORIES = ("databases", "funcs", "colls", "pragmas", "mods", "comps")
CATALOGS = ("tables", "views", "indexes", "triggers")
SHORTCUTS = INVENTORIES + CATALOGS + ("stats",)


def test_inventories_on_two_connections(db, open_db):
    peer = open_db()
    db.execute("ATTACH ':memory:' AS aux")
    db.create_collation("LOCAL_SURFACE", lambda a, b: (a > b) - (a < b))
    for arity in (1, 2):
        db.create_function("surface_fn", arity, lambda *args: len(args))
    for handle in (db, peer):
        for name in INVENTORIES:
            compare(handle, name)
    assert db.execute("SELECT count(*) FROM funcs WHERE name='surface_fn'").fetchone() == (2,)
    assert peer.execute("SELECT count(*) FROM funcs WHERE name='surface_fn'").fetchone() == (0,)


def test_catalog_and_inventories_together(catalog):
    for name in SHORTCUTS:
        compare(catalog, name)
    counts = [catalog.execute(f"SELECT count(*) FROM {name}").fetchone()[0] for name in CATALOGS]
    assert counts == [2, 1, 2, 1]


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


def test_complete_surface_on_fresh_handles(open_db):
    expected = set(REFERENCES)
    assert len(expected) == 11 and expected == set(SHORTCUTS)
    for db in (open_db(), open_db()):
        assert expected <= {name for name, in db.execute("SELECT name FROM pragma_module_list")}
        for schema in ("main", "temp"):
            assert db.execute(f"SELECT count(*) FROM {schema}.sqlite_schema").fetchone() == (0,)
        for name in SHORTCUTS:
            compare(db, name)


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
