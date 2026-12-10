from contextlib import closing
import sqlite3

import pytest


def test_default_and_live_collations(connection):
    db = connection()
    db.execute("PRAGMA trusted_schema = OFF")
    db.create_collation("CUSTOM", lambda a, b: (a > b) - (a < b))
    expected = db.execute("SELECT name FROM pragma_collation_list ORDER BY name").fetchall()
    assert db.execute("SELECT * FROM information_schema.collations").fetchall() == expected
    assert db.execute("SELECT * FROM infoschema_collations").fetchall() == expected


@pytest.mark.parametrize("value,autoactivates", [
    (None, True), ("", True), ("0", True),
    ("1", False), ("00", False), ("0 ", False), ("false", False),
])
def test_autoactivation_switch(monkeypatch, extension_path, value, autoactivates, environ_enabled):
    key = "SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE"
    if value is None:
        monkeypatch.delenv(key, raising=False)
    else:
        monkeypatch.setenv(key, value)
    with closing(sqlite3.connect(":memory:")) as db:
        if extension_path:
            db.enable_load_extension(True)
            db.load_extension(extension_path)
        attached = {row[1] for row in db.execute("PRAGMA database_list")}
        assert ("information_schema" in attached) == autoactivates
        db.execute("SELECT isa()")
        assert db.execute("SELECT count(*) FROM information_schema.sqlite_schema "
                          "WHERE type='view'").fetchone() == (18 + environ_enabled,)


def test_old_omit_variable_allows_autoactivation(connection, monkeypatch, environ_enabled):
    monkeypatch.setenv("OMIT_INFOSCHEMA_AUTOACTIVATE", "1")
    db = connection()
    assert db.execute("SELECT count(*) FROM information_schema.sqlite_schema "
                      "WHERE type='view'").fetchone() == (18 + environ_enabled,)


def test_detach_and_noop(connection):
    db = connection(manual=True)
    assert db.execute("SELECT isa('meta__demo', '9')").fetchone() == (None,)
    db.execute("SELECT * FROM meta__demo.collations9").fetchall()
    db.execute("SELECT isa('select', 'bad-suffix')")
    db.execute("DETACH meta__demo")
    db.execute("SELECT isa(NULL, '')")
    db.execute("SELECT * FROM information_schema.collations").fetchall()


@pytest.mark.parametrize("schema,suffix", [
    ("select", ""), ("9schema", ""), ("a-b", ""), ("a" * 19, ""),
    ("meta", "1234567"), ("meta", "foo.bar"), ("a\x00b", ""), (5, None),
])
def test_invalid_name_then_retry(connection, schema, suffix):
    db = connection(manual=True)
    with pytest.raises(sqlite3.DatabaseError):
        db.execute("SELECT isa(?, ?)", (schema, suffix)).fetchone()
    db.execute("SELECT isa('', 'abcdef')")
    db.execute("SELECT * FROM information_schema.collationsabcdef").fetchall()


def test_preserve_attachment(connection):
    db = connection(manual=True)
    db.execute("ATTACH ':memory:' AS occupied")
    db.execute("CREATE TABLE occupied.kept(x)")
    with pytest.raises(sqlite3.DatabaseError):
        db.execute("SELECT isa('occupied')")
    db.execute("SELECT * FROM occupied.kept").fetchall()
    db.execute("SELECT isa('_')")


def test_default_schema_collision_and_retry(monkeypatch, extension_path):
    # Reserve the default name before either activation path runs.
    monkeypatch.setenv("SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE", "1")
    db = sqlite3.connect(":memory:")
    try:
        db.execute("ATTACH ':memory:' AS information_schema")
        monkeypatch.delenv("SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE")
        if extension_path:
            db.enable_load_extension(True)

        def activate():
            if extension_path:
                db.load_extension(extension_path)
            else:
                db.execute("SELECT isa()")

        with pytest.raises(sqlite3.OperationalError, match="already in use"):
            activate()
        assert ("infoschema_collations",) not in db.execute("PRAGMA module_list").fetchall()
        db.execute("DETACH information_schema")
        activate()
        db.execute("SELECT * FROM information_schema.collations").fetchall()
    finally:
        db.close()


@pytest.mark.parametrize("rollback", ["ROLLBACK TO caller", "ROLLBACK"])
def test_db_browser_execute_sql(connection, extension_path, rollback, environ_enabled):
    db = connection()
    db.execute("DETACH information_schema")
    db.execute("CREATE TABLE edits(value)")
    db.execute("SAVEPOINT caller")
    db.execute("INSERT INTO edits VALUES (42)")
    activate = "SELECT isa() LIMIT 50 OFFSET 0"
    if extension_path:
        with pytest.raises(sqlite3.DatabaseError, match="autocommit"):
            db.execute(activate)
    else:
        assert db.execute(activate).fetchone() == (None,)
        assert db.execute("SELECT isa('ignored')").fetchone() == (None,)
    assert db.execute("SELECT value FROM edits").fetchone() == (42,)
    db.execute(rollback)
    if rollback.startswith("ROLLBACK TO"):
        db.execute("RELEASE caller")
    assert db.execute("SELECT value FROM edits").fetchall() == []
    if extension_path:
        db.execute(activate)
    views = db.execute("SELECT name FROM information_schema.sqlite_schema WHERE type='view'")
    names = [name for name, in views]
    assert len(names) == 18 + environ_enabled
    for name in names:
        if name == "environ":
            db.execute("SELECT name FROM information_schema.environ LIMIT 1").fetchone()
        else:
            db.execute(f"SELECT * FROM information_schema.{name}").fetchall()


def test_direct_only_and_arity(connection):
    db = connection()
    db.execute("PRAGMA trusted_schema = ON")
    db.execute("CREATE VIEW indirect AS SELECT isa()")
    with pytest.raises(sqlite3.DatabaseError, match="unsafe use"):
        db.execute("SELECT * FROM indirect")
    with pytest.raises(sqlite3.DatabaseError, match="two arguments"):
        db.execute("SELECT isa(NULL, NULL, NULL)")


def test_maximum_width_and_fresh_defaults(connection):
    db = connection(manual=True)
    name = "a" * 18
    db.execute("SELECT isa(?, 'ABC123')", (name,))
    db.execute(f"SELECT * FROM {name}.collationsABC123").fetchall()
    db.execute(f"DETACH {name}")
    db.execute("SELECT isa('restarted', NULL)")
    db.execute("SELECT * FROM restarted.collations").fetchall()


@pytest.mark.parametrize("name,suffix,expected_schema,expected_suffix", [
    ("custom", None, "custom", ""),
    (None, "_x", "information_schema", "_x"),
    ("abcdefghijklmnopqr", "ABC123", "abcdefghijklmnopqr", "ABC123"),
    ("", "9", "information_schema", "9"),
    ("custom", "", "custom", ""),
    ("", "", "information_schema", ""),
])
def test_startup_names(connection, monkeypatch, name, suffix, expected_schema, expected_suffix, environ_enabled):
    for key, value in [("SQLITE_INFOSCHEMA_NAME", name), ("SQLITE_INFOSCHEMA_SUFFIX", suffix)]:
        if value is None:
            monkeypatch.delenv(key, raising=False)
        else:
            monkeypatch.setenv(key, value)
    db = connection()
    names = {row[0] for row in db.execute(
        f"SELECT name FROM {expected_schema}.sqlite_schema WHERE type='view'"
    )}
    inventories = {"collations", "compile_options", "functions", "modules",
                   "pragmas", "databases", "main_schema", "stats", "tables", "tables_nosqlite",
                   "tables_columns", "views", "views_columns", "triggers", "indexes",
                   "indexes_nosqlite", "fkeys", "fkey_src_indexes"}
    if environ_enabled:
        inventories.add("environ")
    assert names == {view + expected_suffix for view in inventories}
    db.execute(f"SELECT * FROM {expected_schema}.collations{expected_suffix}").fetchall()
    db.execute(f"DETACH {expected_schema}")
    db.execute("SELECT isa()")
    db.execute("SELECT * FROM information_schema.collations").fetchall()


@pytest.mark.parametrize("key,value", [
    ("SQLITE_INFOSCHEMA_NAME", "select"),
    ("SQLITE_INFOSCHEMA_NAME", "9meta"),
    ("SQLITE_INFOSCHEMA_NAME", "a" * 19),
    ("SQLITE_INFOSCHEMA_SUFFIX", "1234567"),
    ("SQLITE_INFOSCHEMA_SUFFIX", "_é"),
])
def test_invalid_startup_name(connection, monkeypatch, key, value):
    monkeypatch.setenv(key, value)
    with pytest.raises(sqlite3.DatabaseError):
        connection()
    db = connection(manual=True)
    db.execute("SELECT isa()")
    db.execute("SELECT * FROM information_schema.collations").fetchall()
    monkeypatch.delenv(key)
    connection().execute("SELECT * FROM information_schema.collations").fetchall()
