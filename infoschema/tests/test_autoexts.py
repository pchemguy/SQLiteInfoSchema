"""Check built-in and dispatched entries independently of the active Python build."""

from itertools import product
from pathlib import Path
import shutil
import sqlite3
import subprocess

import pytest


GENERATOR = Path(__file__).resolve().parents[2] / "tool" / "patch_sqlite_misc_autoext.tcl"
BUILTINS = (
    "fts3", "fts5", "icu", "rtree",
    "dbpage_vtab", "dbstat_vtab", "stmtvtab", "bytecode_vtab",
)


def test_dispatcher_registry(tmp_path):
    tcl = shutil.which("tclsh") or shutil.which("jimsh0")
    cc = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")
    if not tcl or not cc:
        pytest.skip("dispatcher generation requires Tcl and a GCC-compatible C compiler")

    def generate(*sources):
        subprocess.run([tcl, GENERATOR, *sources], cwd=tmp_path, check=True)
        return (tmp_path / "misc_ext_init.c").read_bytes()

    for name in ("Csv", "Compress"):
        (tmp_path / f"{name}.c").write_text(
            f'int sqlite3{name}Init(sqlite3 *db) {{\n'
            f'    puts("{name}");\n'
            '    return SQLITE_OK;\n'
            '}\n'
        )
    # The static spelling loses the underscore after the digit.
    (tmp_path / "Json2Text.c").write_text("""
int sqlite3Json2TextInit(sqlite3 *db) {
    puts("Json2Text");
    return SQLITE_OK;
}

#ifndef SQLITE_CORE
int sqlite3_json2_text_init(void);
#endif
""")
    generate("Json2Text.c", "Csv.c")
    first = generate("Compress.c", "Csv.c")
    assert generate("Csv.c", "Json2Text.c", "Compress.c") == first

    (tmp_path / "probe.c").write_text("""
#include <stdio.h>
#define SQLITE_CORE
#define SQLITE_OK 0
typedef struct sqlite3 sqlite3;
#include "misc_ext_init.c"
#include "Compress.c"
#include "Csv.c"
#include "Json2Text.c"

int main(void) {
    puts(SQLITE_AUTOEXT_LIST);
    return sqlite3ExtraAutoExtInit(NULL);
}
""")
    executable = tmp_path / "probe.exe"
    modules = {"compress": "Compress", "csv": "Csv", "json2_text": "Json2Text"}

    for mask in product((False, True), repeat=len(modules)):
        selected = [name for name, enabled in zip(modules, mask) if enabled]
        # A defined guard includes the initializer even when its value is zero.
        flags = [f"-DSQLITE_ENABLE_{name.upper()}=0" for name in selected]
        # Built-in names belong to infoschema.c, outside the generated fragment.
        flags.extend(f"-DSQLITE_ENABLE_{name.upper()}" for name in BUILTINS)
        subprocess.run([cc, *flags, "probe.c", "-o", executable], cwd=tmp_path, check=True)
        entries, *calls = subprocess.check_output([executable], text=True).splitlines()
        assert entries == "".join(f'"{name}",' for name in selected)
        assert calls == [modules[name] for name in selected]


@pytest.mark.parametrize("trusted", [0, 1])
def test_autoexts_view(connection, optional_views, trusted):
    db = connection()
    db.execute(f"PRAGMA trusted_schema = {trusted}")
    assert not db.execute(
        "SELECT 1 FROM pragma_module_list WHERE name='infoschema_autoexts'"
    ).fetchall()
    expected = "autoexts" in optional_views
    present = db.execute(
        "SELECT 1 FROM information_schema.sqlite_schema "
        "WHERE type='view' AND name='autoexts'"
    ).fetchone() is not None
    assert present == expected, f"information_schema.autoexts expected={expected}, present={present}"

    query = "SELECT * FROM information_schema.autoexts"
    if not expected:
        with pytest.raises(sqlite3.OperationalError, match="no such table"):
            db.execute(query)
        return

    cursor = db.execute(query)
    assert [column[0] for column in cursor.description] == ["name"]
    rows = cursor.fetchall()
    assert rows == sorted(set(rows))
    assert all(name and name == name.lower() for name, in rows)
    assert ("infoschema",) in rows
    options = {row[0] for row in db.execute("PRAGMA compile_options")}
    for name in BUILTINS:
        if f"ENABLE_{name.upper()}" in options:
            assert (name,) in rows
    db.execute("DETACH information_schema")

    def deny_registry(action, name, column, schema, source):
        if action == sqlite3.SQLITE_CREATE_VIEW and name == "autoexts_info":
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK

    db.set_authorizer(deny_registry)
    with pytest.raises(sqlite3.DatabaseError):
        db.execute("SELECT isa('meta', '_info')")
    db.set_authorizer(None)
    assert "meta" not in {row[1] for row in db.execute("PRAGMA database_list")}

    db.execute("SELECT isa('meta', '_info')")
    assert db.execute("SELECT name FROM meta.autoexts_info").fetchall() == rows
    db.execute("DETACH meta")
    db.execute("SELECT isa()")
    assert db.execute(query).fetchall() == rows
