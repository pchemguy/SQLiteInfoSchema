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


def attached_schemas(db):
    return {row[1] for row in db.execute("PRAGMA database_list")} - {"main", "temp"}


@pytest.mark.parametrize("value,allows_startup", [
    (None, True), ("", True), ("0", True),
    ("1", False), ("00", False), ("0 ", False), ("false", False),
])
def test_autoactivation_switch(raw_connection, monkeypatch, value, allows_startup,
                               autoactivate, environ_enabled):
    if value is not None:
        monkeypatch.setenv("SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE", value)
    db = raw_connection()
    expected = {"information_schema"} if autoactivate and allows_startup else set()
    assert attached_schemas(db) == expected
    db.execute("SELECT isa()")
    assert db.execute("SELECT count(*) FROM information_schema.sqlite_schema "
                      "WHERE type='view'").fetchone() == (18 + environ_enabled,)


def test_old_omit_variable_is_ignored(raw_connection, monkeypatch, autoactivate, environ_enabled):
    monkeypatch.setenv("OMIT_INFOSCHEMA_AUTOACTIVATE", "1")
    db = raw_connection()
    if autoactivate:
        assert attached_schemas(db) == {"information_schema"}
        assert db.execute("SELECT count(*) FROM information_schema.sqlite_schema "
                          "WHERE type='view'").fetchone() == (18 + environ_enabled,)
    else:
        assert not attached_schemas(db)


def test_manual_activation_ignores_startup_settings(connection, monkeypatch, environ_enabled):
    monkeypatch.setenv("SQLITE_INFOSCHEMA_NAME", "select")
    monkeypatch.setenv("SQLITE_INFOSCHEMA_SUFFIX", "invalid-name")
    db = connection(manual=True)
    assert not attached_schemas(db)
    helpers = "SELECT name FROM pragma_module_list WHERE name GLOB 'infoschema_*'"
    assert db.execute(helpers).fetchall() == []
    assert db.execute("SELECT isa('meta', '_x')").fetchone() == (None,)
    assert attached_schemas(db) == {"meta"}
    assert len(db.execute(helpers).fetchall()) == 18 + environ_enabled
    assert db.execute("SELECT value FROM meta.stats_x WHERE name='sqlite_version'").fetchone() == (
        sqlite3.sqlite_version,
    )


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


def test_default_schema_collision_and_retry(monkeypatch, extension_path, autoactivate):
    # Reserve the default name before either activation path runs.
    monkeypatch.setenv("SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE", "1")
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("ATTACH ':memory:' AS information_schema")
        monkeypatch.delenv("SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE")
        if extension_path:
            db.enable_load_extension(True)
            if not autoactivate:
                db.load_extension(extension_path)

        def activate():
            if extension_path and autoactivate:
                db.load_extension(extension_path)
            else:
                db.execute("SELECT isa()")

        with pytest.raises(sqlite3.OperationalError, match="already in use"):
            activate()
        assert ("infoschema_collations",) not in db.execute("PRAGMA module_list").fetchall()
        db.execute("DETACH information_schema")
        activate()
        db.execute("SELECT * FROM information_schema.collations").fetchall()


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
def test_startup_names(raw_connection, monkeypatch, name, suffix, expected_schema,
                       expected_suffix, autoactivate, environ_enabled):
    for key, value in [("SQLITE_INFOSCHEMA_NAME", name), ("SQLITE_INFOSCHEMA_SUFFIX", suffix)]:
        if value is None:
            monkeypatch.delenv(key, raising=False)
        else:
            monkeypatch.setenv(key, value)
    db = raw_connection()
    if not autoactivate:
        assert not attached_schemas(db)
        db.execute("SELECT isa()")
        expected_schema, expected_suffix = "information_schema", ""
    assert attached_schemas(db) == {expected_schema}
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
def test_invalid_startup_name(raw_connection, connection, monkeypatch, key, value, autoactivate):
    monkeypatch.setenv(key, value)
    if autoactivate:
        with pytest.raises(sqlite3.DatabaseError):
            raw_connection()
        db = connection(manual=True)
    else:
        db = raw_connection()
    assert not attached_schemas(db)
    db.execute("SELECT isa()")
    db.execute("SELECT * FROM information_schema.collations").fetchall()
    monkeypatch.delenv(key)
    connection().execute("SELECT * FROM information_schema.collations").fetchall()
