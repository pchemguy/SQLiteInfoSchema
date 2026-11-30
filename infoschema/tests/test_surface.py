import json
from pathlib import Path
import subprocess
import sys

from contracts import REFERENCES, assert_rows, compare


INVENTORIES = ("databases", "funcs", "colls", "pragmas", "mods", "comps")
CATALOGS = ("tables", "views", "indexes", "triggers")
SHORTCUTS = INVENTORIES + CATALOGS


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
