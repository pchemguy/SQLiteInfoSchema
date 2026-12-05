from collections import Counter
from contextlib import closing
import os
import sqlite3
import sys

import pytest

from contracts import (
    NATIVE_INVENTORIES, REFERENCES, STATS_SQL_MODULES, assert_rows, compare, native_inventory, rows,
)


@pytest.fixture
def db(open_db, omit_autoactivation):
    return open_db()


def schemas(db):
    return [name for _, name, _ in rows(db, "PRAGMA database_list")]


INVENTORY_COLUMNS = {
    "functions": ("name", "builtin", "type", "enc", "narg", "flags"),
    "modules": ("name",),
    "collations": ("seq", "name"),
    "pragmas": ("name",),
    "databases": ("seq", "name", "file"),
    "compile_options": ("name", "value"),
}


COMPANION_TABLES = (
    "~config", "~catalog", "~modules", "~collations", "~compile_options", "~functions", "~pragmas",
    "~tables", "~views", "~indexes", "~triggers", "~databases", "~stats", "~table_xinfo",
    "~tables_columns", "~views_columns",
)


CATALOG_AND_STATS_COLUMNS = {
    "tables": ("name", "type", "ncol", "wr", "strict", "sql"),
    "views": ("name", "type", "ncol", "wr", "strict", "sql"),
    "tables_columns": ("table_name", "cid", "name", "type", "notnull", "dflt_value", "pk", "hidden"),
    "views_columns": ("view_name", "cid", "name", "type", "notnull", "dflt_value", "pk", "hidden"),
    "indexes": ("name", "tbl_name", "sql"),
    "triggers": ("name", "sql"),
    "stats": ("name", "value"),
}


def expected_views(prefix=""):
    return [(prefix + name,) for name in sorted((*INVENTORY_COLUMNS, *CATALOG_AND_STATS_COLUMNS, "main_schema"))]


def companion_views(db, schema="information_schema"):
    return rows(db, f"SELECT name FROM {schema}.sqlite_schema WHERE type='view' ORDER BY name")


@pytest.mark.parametrize("trusted", [0, 1])
def test_inventory_views_use_live_metadata(db, open_db, trusted):
    peer = open_db()
    for handle in (db, peer):
        handle.execute(f"PRAGMA trusted_schema={trusted}")
        assert rows(handle, "SELECT isa('metadata', 'app_')") == [(0,)]
        assert companion_views(handle, "metadata") == expected_views("app_")

    db.create_function("local_inventory", 1, lambda value: value)
    db.create_collation("local_inventory", lambda left, right: (left > right) - (left < right))
    db.execute("ATTACH ':memory:' AS local_inventory")
    for handle in (db, peer):
        for name, columns in INVENTORY_COLUMNS.items():
            reference = REFERENCES[name]
            if name == "modules":
                expected = sorted((module,) for module, in rows(handle, "PRAGMA module_list")
                                  if not module.startswith("pragma_"))
            elif name in NATIVE_INVENTORIES:
                expected = native_inventory(handle, name)
            else:
                rows(handle, reference)
                expected = rows(handle, reference)
            cursor = handle.execute(f"SELECT * FROM metadata.app_{name}")
            assert tuple(field[0] for field in cursor.description) == columns
            assert_rows(name, cursor.fetchall(), expected)
        assert rows(handle, "PRAGMA trusted_schema") == [(trusted,)]
    for name in ("functions", "collations", "databases"):
        sql = f"SELECT name FROM metadata.app_{name} WHERE name='local_inventory'"
        assert rows(db, sql) == [("local_inventory",)]
        assert rows(peer, sql) == []


@pytest.mark.parametrize("trusted", [0, 1])
def test_database_view_reads_native_inventory_and_recovers(db, open_db, tmp_path, trusted):
    peer = open_db()
    for handle in (db, peer):
        handle.execute(f"PRAGMA trusted_schema={trusted}")
        assert rows(handle, "SELECT isa('metadata', 'app_')") == [(0,)]

    db.execute("CREATE TEMP TABLE pragma_database_list(seq, name, file)")
    db.execute("INSERT INTO temp.pragma_database_list VALUES (99, 'shadow', '')")
    db.execute("ATTACH ? AS aux", (str(tmp_path / "attached.sqlite"),))
    view = "SELECT * FROM metadata.app_databases"
    registry = rows(db, "PRAGMA module_list")
    assert ("pragma_database_list",) not in registry
    assert rows(db, view) == native_inventory(db, "databases")
    assert rows(peer, view) == native_inventory(peer, "databases")
    assert [name for _, name, _ in rows(db, view)] == ["main", "temp", "metadata", "aux"]
    assert [name for _, name, _ in rows(peer, view)] == ["main", "metadata"]
    assert rows(db, "PRAGMA module_list") == registry

    def authorizer(action, subject, argument, database, source):
        if action == sqlite3.SQLITE_PRAGMA and subject == "database_list":
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK

    db.set_authorizer(authorizer)
    with pytest.raises(sqlite3.DatabaseError) as error:
        rows(db, view)
    assert error.value.sqlite_errorcode == sqlite3.SQLITE_AUTH
    db.set_authorizer(None)
    db.execute("DETACH aux")
    assert rows(db, view) == native_inventory(db, "databases")
    assert [name for _, name, _ in rows(db, view)] == ["main", "temp", "metadata"]


@pytest.mark.parametrize("trusted", [0, 1])
@pytest.mark.parametrize("schema,prefix", [("information_schema", ""), ("metadata", "app_")])
def test_module_inventory_view_filters_pragma_names(db, trusted, schema, prefix):
    db.execute(f"PRAGMA trusted_schema={trusted}")
    expected = sorted(rows(db, "PRAGMA module_list"))
    visible = [(name,) for name, in expected if not name.startswith("pragma_")]
    assert ("infoschema_helper",) in expected
    assert ("pragma_module_list",) not in expected
    assert rows(db, "SELECT isa(?, ?)", (schema, prefix)) == [(0,)]
    assert sorted(rows(db, "PRAGMA module_list")) == expected
    assert rows(db, f'SELECT * FROM {schema}."~modules" ORDER BY name') == expected
    assert rows(db, f"SELECT * FROM {schema}.{prefix}modules") == visible
    assert sorted(rows(db, "PRAGMA module_list")) == expected

    rows(db, "SELECT * FROM pragma_module_list LIMIT 0")
    registry = sorted([*expected, ("pragma_module_list",)])
    assert rows(db, f'SELECT * FROM {schema}."~modules" ORDER BY name') == registry
    assert rows(db, f"SELECT * FROM {schema}.{prefix}modules") == visible


@pytest.mark.parametrize("trusted", [0, 1])
@pytest.mark.parametrize("schema,prefix", [("information_schema", ""), ("metadata", "app_")])
def test_migrated_inventory_views_use_native_instances(db, trusted, schema, prefix):
    db.execute(f"PRAGMA trusted_schema={trusted}")
    registry = sorted(rows(db, "PRAGMA module_list"))
    assert rows(db, "SELECT isa(?, ?)", (schema, prefix)) == [(0,)]
    for name in NATIVE_INVENTORIES:
        expected = native_inventory(db, name)
        assert Counter(rows(db, f'SELECT * FROM {schema}."~{name}"')) == Counter(expected)
        assert_rows(name, rows(db, f"SELECT * FROM {schema}.{prefix}{name}"), expected)
    functions = native_inventory(db, "functions")
    filtered = [row for row in functions if row[-1] == 0]
    assert len(filtered) < len(functions)
    for source in ('"~functions"', f"{prefix}functions"):
        assert Counter(rows(db, f"SELECT * FROM {schema}.{source} WHERE flags = 0")) == Counter(filtered)
    assert sorted(rows(db, "PRAGMA module_list")) == registry


@pytest.mark.parametrize("trusted", [0, 1])
@pytest.mark.parametrize("schema,prefix", [("information_schema", ""), ("metadata", "app_")])
def test_catalog_and_stats_companion_views(omit_autoactivation, catalog, trusted, schema, prefix):
    catalog.execute(f"PRAGMA trusted_schema={trusted}")
    assert rows(catalog, "SELECT isa(?, ?)", (schema, prefix)) == [(0,)]
    assert companion_views(catalog, schema) == expected_views(prefix)
    for name, columns in CATALOG_AND_STATS_COLUMNS.items():
        reference = REFERENCES[name].replace("information_schema.", f"{schema}.")
        rows(catalog, reference)
        expected = rows(catalog, reference)
        cursor = catalog.execute(f"SELECT * FROM {schema}.{prefix}{name}")
        assert tuple(field[0] for field in cursor.description) == columns
        assert_rows(name, cursor.fetchall(), expected)
    assert rows(catalog, f"SELECT name FROM {schema}.{prefix}stats WHERE name GLOB '*_count'") == []
    catalog.execute("SAVEPOINT catalog_changes")
    catalog.execute("CREATE TABLE main.pending(id)")
    assert rows(catalog, f"SELECT name FROM {schema}.{prefix}tables WHERE name='pending'") == [("pending",)]
    assert rows(catalog, f"SELECT value FROM {schema}.{prefix}stats WHERE name='tables'") == [(3,)]
    catalog.execute("ROLLBACK TO catalog_changes")
    catalog.execute("RELEASE catalog_changes")
    assert rows(catalog, f"SELECT name FROM {schema}.{prefix}tables WHERE name='pending'") == []
    assert rows(catalog, f"SELECT value FROM {schema}.{prefix}stats WHERE name='tables'") == [(2,)]


@pytest.mark.parametrize("trusted", [0, 1])
def test_companion_stats_view_uses_local_schema_helper(omit_autoactivation, catalog, trusted):
    catalog.execute(f"PRAGMA trusted_schema={trusted}")
    assert rows(catalog, "SELECT isa('metadata', 'app_')") == [(0,)]
    catalog.executescript("""
        PRAGMA main.user_version=11;
        PRAGMA aux.user_version=22;
        CREATE TEMP TABLE stats(name, value);
        CREATE TEMP TABLE pragma_user_version(user_version);
        INSERT INTO temp.pragma_user_version VALUES (99);
        CREATE VIEW metadata.aux_stats AS SELECT * FROM "~stats"('aux');
    """)
    registry = set(rows(catalog, "PRAGMA module_list"))
    assert registry.isdisjoint(STATS_SQL_MODULES)
    default = rows(catalog, "SELECT * FROM metadata.app_stats")
    registry.update(STATS_SQL_MODULES)
    registry.add(("pragma_table_list",))
    assert dict(default)["modules"] == sum(not name.startswith("pragma_") for name, in registry)
    assert default == rows(catalog, 'SELECT * FROM metadata."~stats"()')
    assert len(default) == 16 and dict(default)["user_version"] == 11
    for arg in (None, "", "main"):
        assert rows(catalog, 'SELECT * FROM metadata."~stats"(?)', (arg,)) == default
    assert dict(rows(catalog, "SELECT * FROM metadata.aux_stats"))["user_version"] == 22
    assert set(rows(catalog, "PRAGMA module_list")) == registry

    assert ("pragma_page_count",) not in registry
    rows(catalog, "SELECT * FROM pragma_page_count LIMIT 0")
    assert set(rows(catalog, 'SELECT name FROM metadata."~modules"')) == registry | {("pragma_page_count",)}
    assert rows(catalog, "SELECT count(*) FROM metadata.app_modules") == [(dict(default)["modules"],)]
    assert rows(catalog, "SELECT * FROM metadata.app_stats") == default


@pytest.mark.parametrize("trusted", [0, 1])
def test_companion_typed_catalog_helpers_in_views(omit_autoactivation, catalog, trusted):
    catalog.execute(f"PRAGMA trusted_schema={trusted}")
    assert rows(catalog, "SELECT isa('metadata', 'app_')") == [(0,)]
    for name in ("tables", "views", "indexes", "triggers"):
        helper = f'metadata."~{name}"'
        view = f"metadata.app_{name}"
        ddl = rows(catalog, "SELECT sql FROM metadata.sqlite_schema WHERE name=?", (f"app_{name}",))[0][0]
        assert f'FROM "~{name}" ORDER BY' in ddl

        main = rows(catalog, REFERENCES[name].replace("information_schema.", "metadata."))
        assert rows(catalog, f"SELECT * FROM {view}") == main
        columns = ", ".join(CATALOG_AND_STATS_COLUMNS[name])
        assert rows(catalog, f"SELECT {columns} FROM {helper}()") == main
        for argument in (None, "", "main"):
            assert rows(catalog, f"SELECT {columns} FROM {helper}(?)", (argument,)) == main

        catalog.execute(f"""CREATE VIEW metadata.aux_{name} AS SELECT * FROM "~{name}"('aux')""")
        aux = rows(catalog, f"SELECT * FROM {helper}('aux')")
        assert aux and aux != main
        assert rows(catalog, f"SELECT * FROM metadata.aux_{name}") == aux

    catalog.execute("SAVEPOINT pending_catalog")
    catalog.execute("CREATE TABLE aux.staged(value)")
    assert rows(catalog, "SELECT name FROM metadata.aux_tables WHERE name='staged'") == [("staged",)]
    assert rows(catalog, "SELECT name FROM metadata.app_tables WHERE name='staged'") == []
    catalog.execute("ROLLBACK TO pending_catalog")
    catalog.execute("RELEASE pending_catalog")
    assert rows(catalog, "SELECT name FROM metadata.aux_tables WHERE name='staged'") == []


@pytest.mark.parametrize("prefix", ["app__", "APP__", "app__audit_"])
def test_view_prefix_preserves_readable_sources(db, prefix):
    db.execute("PRAGMA trusted_schema=OFF")
    assert rows(db, "SELECT isa('metadata', ?)", (prefix,)) == [(0,)]
    assert companion_views(db, "metadata") == expected_views(prefix)
    db.execute("CREATE TABLE metadata.keep(value)")
    assert rows(db, "SELECT isa('', ?)", (prefix,)) == [(0,)]
    assert rows(db, "SELECT name FROM metadata.sqlite_schema WHERE name='keep'") == [("keep",)]
    db.execute("DETACH metadata")
    assert rows(db, "SELECT isa()") == [(0,)]
    assert schemas(db) == ["main", "information_schema"]
    assert companion_views(db) == expected_views()
    for name in (*INVENTORY_COLUMNS, *CATALOG_AND_STATS_COLUMNS):
        rows(db, f"SELECT * FROM information_schema.{name}")


def test_activation_flags_and_arguments(db):
    flags = rows(db, "SELECT narg, flags FROM pragma_function_list WHERE name='isa' ORDER BY narg")
    assert [arity for arity, _ in flags] == [0, 1, 2]
    assert all(value & 0x80000 for _, value in flags)
    for args in [(None,), (1,), (b"x",), ("select",), ("main",), ("temp",),
                 ("0x",), ("bad-name",), ("x y",), ("x\x00y",), ("x", "q;"),
                 ("x$y",), ("caf\u00e9",), ("x", "0p"), ("x", "p$"), ("x", "p\u00e9"),
                 ("x", 1), ("NULL", None)]:
        placeholders = ",".join("?" for _ in args)
        with pytest.raises(sqlite3.OperationalError, match="isa:"):
            rows(db, f"SELECT isa({placeholders})", args)
    with pytest.raises(sqlite3.OperationalError, match="wrong number"):
        rows(db, "SELECT isa('', '', 1)")
    assert schemas(db) == ["main"]
    assert rows(db, "SELECT isa('_meta2', '_app1_')") == [(0,)]
    assert companion_views(db, "_meta2") == expected_views("_app1_")


def test_system_object_filter_follows_companion_config(db, open_db):
    db.executescript("""
        CREATE TABLE widget(id INTEGER PRIMARY KEY AUTOINCREMENT, code UNIQUE);
        CREATE TABLE sqliteXdemo(id);
        CREATE INDEX sqliteXcode ON sqliteXdemo(id);
    """)
    assert rows(db, "SELECT isa('metadata', 'app_')") == [(0,)]
    db.execute("CREATE VIRTUAL TABLE temp.independent USING infoschema_helper(NULL, 'tables')")
    peer = open_db()
    peer.execute("SELECT isa('metadata', 'app_')")
    config = 'SELECT value, typeof(value) FROM metadata."~config"'
    set_filter = 'INSERT INTO metadata."~config" VALUES (\'hide_system\', ?)'
    tables = "SELECT name FROM metadata.app_tables"
    indexes = "SELECT name FROM metadata.app_indexes"
    assert rows(db, config) == [(1, "integer")]
    assert rows(db, tables) == [("sqliteXdemo",), ("widget",)]
    assert rows(db, indexes) == [("sqliteXcode",)]

    db.execute(set_filter, (0,))
    assert rows(db, config) == [(0, "integer")]
    assert rows(db, tables) == [("sqliteXdemo",), ("sqlite_sequence",), ("widget",)]
    assert rows(db, indexes) == [("sqliteXcode",), ("sqlite_autoindex_widget_1",)]
    assert rows(db, "SELECT name FROM temp.independent") == [("sqliteXdemo",), ("widget",)]
    assert rows(peer, config) == [(1, "integer")]
    assert rows(db, "SELECT isa()") == [(0,)]
    assert rows(db, config) == [(0, "integer")]

    for value, storage, show_system in (
        (2, "integer", False), (0.0, "real", True), ("0", "text", True),
        ("1", "text", False), ("invalid", "text", False), (b"0", "blob", False),
    ):
        db.execute(set_filter, (value,))
        assert rows(db, config) == [(value, storage)]
        assert (("sqlite_sequence",) in rows(db, tables)) == show_system
        assert (("sqlite_autoindex_widget_1",) in rows(db, indexes)) == show_system
        assert rows(db, "SELECT name, value FROM metadata.app_stats "
                        "WHERE name IN ('tables', 'indexes')") == [
            ("tables", 2 + show_system), ("indexes", 1 + show_system),
        ]

    db.execute(set_filter, (0,))
    with pytest.raises(sqlite3.IntegrityError):
        db.execute(set_filter, (None,))
    assert rows(db, config) == [(0, "integer")]
    db.commit()
    db.execute("SAVEPOINT visibility")
    db.execute(set_filter, (1,))
    assert rows(db, config) == [(1, "integer")]
    assert rows(db, tables) == [("sqliteXdemo",), ("widget",)]
    assert rows(db, indexes) == [("sqliteXcode",)]
    db.execute("ROLLBACK TO visibility")
    db.execute("RELEASE visibility")
    assert rows(db, config) == [(0, "integer")]
    assert ("sqlite_sequence",) in rows(db, tables)
    db.execute('DELETE FROM metadata."~config" WHERE property=\'hide_system\'')
    assert rows(db, config) == []
    assert rows(db, tables) == [("sqliteXdemo",), ("widget",)]

    db.execute(set_filter, (0,))
    db.commit()
    db.execute("DETACH DATABASE metadata")
    assert rows(db, "SELECT isa('metadata', 'app_')") == [(0,)]
    assert rows(db, config) == [(1, "integer")]
    assert rows(db, tables) == [("sqliteXdemo",), ("widget",)]
    assert rows(db, indexes) == [("sqliteXcode",)]


@pytest.mark.parametrize("trusted", [0, 1])
def test_activation_view_and_directonly(db, trusted):
    db.execute(f"PRAGMA trusted_schema={trusted}")
    db.executescript("""
        CREATE TABLE widget(id INTEGER PRIMARY KEY, code TEXT UNIQUE);
        CREATE VIEW deferred_activation AS SELECT isa();
        CREATE TRIGGER activate_after_insert AFTER INSERT ON widget BEGIN SELECT isa(); END;
    """)
    assert rows(db, "SELECT isa('metadata', 'app_')") == [(0,)]
    cursor = db.execute("SELECT * FROM metadata.app_main_schema")
    assert [column[0] for column in cursor.description] == ["rowid", "type", "name", "tbl_name", "sql"]
    expected_catalog = rows(db, "SELECT * FROM infoschema_helper")
    assert cursor.fetchall() == expected_catalog
    assert rows(db, 'SELECT * FROM metadata."~catalog"') == expected_catalog
    db.executescript("ATTACH ':memory:' AS aux; CREATE TABLE aux.attached_widget(id)")
    assert rows(db, 'SELECT name FROM metadata."~catalog"(?)', ("aux",)) == [("attached_widget",)]
    assert rows(db, "SELECT * FROM metadata.app_main_schema") == expected_catalog
    assert rows(db, "SELECT sql FROM metadata.sqlite_schema WHERE name='~catalog'") == [
        ('CREATE VIRTUAL TABLE "~catalog" USING infoschema_helper',)
    ]
    with pytest.raises(sqlite3.OperationalError, match="unsafe use"):
        rows(db, "SELECT * FROM deferred_activation")
    with pytest.raises(sqlite3.OperationalError, match="unsafe use"):
        db.execute("INSERT INTO widget VALUES (1, 'a')")
    db.execute("SAVEPOINT schema_change")
    db.execute("CREATE TABLE staged(a)")
    assert rows(db, "SELECT name FROM metadata.app_main_schema WHERE name='staged'") == [("staged",)]
    db.execute("ROLLBACK TO schema_change")
    db.execute("RELEASE schema_change")
    assert rows(db, "SELECT name FROM metadata.app_main_schema WHERE name='staged'") == []


def test_repeated_activation_is_a_noop_and_connection_local(db, open_db):
    peer = open_db()
    assert rows(db, "SELECT isa('x', 'p')") == [(0,)]
    assert schemas(peer) == ["main"]
    db.execute("CREATE TABLE x.cookie(n)")
    assert rows(db, "SELECT isa('', 'q'), isa('X'), isa('meta', 'q'), isa()") == [(0, 0, 0, 0)]
    assert schemas(db) == ["main", "x"]
    assert companion_views(db, "x") == expected_views("p")
    assert rows(db, "SELECT name FROM x.sqlite_schema WHERE name='cookie'") == [("cookie",)]
    db.execute("DETACH x")
    assert rows(db, "SELECT isa('meta')") == [(0,)]
    assert companion_views(db, "meta") == expected_views()
    assert rows(peer, "SELECT isa()") == [(0,)]
    assert schemas(peer) == ["main", "information_schema"]


@pytest.mark.parametrize("active", [False, True])
@pytest.mark.parametrize("keyword", ["NULL", "nUlL", "is", "SELECT"])
def test_activation_rejects_keywords_even_with_an_active_companion(db, active, keyword):
    if active:
        assert rows(db, "SELECT isa()") == [(0,)]
    before = schemas(db)
    with pytest.raises(sqlite3.OperationalError, match="invalid information schema name"):
        rows(db, "SELECT isa(?, 'is_')", (keyword,))
    assert schemas(db) == before


def test_activation_preserves_application_attachments(db):
    assert rows(db, "SELECT isa('meta', 'p')") == [(0,)]
    db.execute("ATTACH ':memory:' AS occupied")
    db.execute("CREATE TABLE occupied.cookie(n)")
    assert rows(db, "SELECT isa('OCCUPIED')") == [(0,)]
    assert companion_views(db, "meta") == expected_views("p")
    db.execute("DETACH meta")
    db.execute("ATTACH ':memory:' AS META")
    db.execute("CREATE VIEW META.pmain_schema AS SELECT 1")
    for name in ("meta", "occupied"):
        with pytest.raises(sqlite3.OperationalError, match="already in use"):
            rows(db, "SELECT isa(?)", (name,))
    assert rows(db, "SELECT isa('other')") == [(0,)]
    assert companion_views(db, "other") == expected_views()
    assert rows(db, "SELECT * FROM META.pmain_schema") == [(1,)]
    assert rows(db, "SELECT name FROM occupied.sqlite_schema") == [("cookie",)]


def test_repeated_activation_preserves_the_callers_savepoint(db):
    assert rows(db, "SELECT isa()") == [(0,)]
    db.execute("CREATE TABLE example(x)")
    db.execute("SAVEPOINT browser")
    db.execute("INSERT INTO example VALUES (42)")
    assert rows(db, "SELECT isa('metadata', 'app_') LIMIT 50 OFFSET 0") == [(0,)]
    assert db.in_transaction
    assert schemas(db) == ["main", "information_schema"]
    assert companion_views(db) == expected_views()
    db.execute("ROLLBACK TO browser")
    db.execute("RELEASE browser")
    assert rows(db, "SELECT * FROM example") == []
    assert rows(db, "SELECT name FROM information_schema.main_schema") == [("example",)]


@pytest.mark.parametrize("action", [sqlite3.SQLITE_ATTACH, sqlite3.SQLITE_CREATE_VIEW])
def test_activation_sql_errors_and_recovery(db, action):
    def authorizer(op, arg1, arg2, database, source):
        return sqlite3.SQLITE_DENY if op == action else sqlite3.SQLITE_OK

    db.set_authorizer(authorizer)
    with pytest.raises(sqlite3.DatabaseError, match="not authorized") as err:
        rows(db, "SELECT isa('meta', 'p')")
    assert err.value.sqlite_errorcode == sqlite3.SQLITE_AUTH
    db.set_authorizer(None)
    assert schemas(db) == ["main"]
    assert rows(db, "SELECT isa('second', 'q')") == [(0,)]
    assert schemas(db) == ["main", "second"]
    assert companion_views(db, "second") == expected_views("q")


def test_activation_accepts_zz_view_prefix_with_tilde_helpers(db):
    db.execute("ATTACH ':memory:' AS aux")
    assert rows(db, "SELECT isa('metadata', 'zz__')") == [(0,)]
    assert schemas(db) == ["main", "aux", "metadata"]
    assert companion_views(db, "metadata") == expected_views("zz__")
    assert rows(db, "SELECT name FROM metadata.sqlite_schema WHERE type='table' ORDER BY name") == [
        (name,) for name in sorted(COMPANION_TABLES)
    ]
    assert rows(db, "SELECT * FROM metadata.zz__functions") == rows(
        db, 'SELECT * FROM metadata."~functions" ORDER BY builtin, name, narg'
    )


def test_activation_catalog_lookup_ignores_same_named_application_table(db):
    db.execute("CREATE TABLE pragma_database_list(seq, name, file)")
    db.execute("ATTACH ':memory:' AS occupied")
    with pytest.raises(sqlite3.OperationalError, match="already in use"):
        rows(db, "SELECT isa('occupied')")
    assert rows(db, "SELECT isa('meta')") == [(0,)]
    assert rows(db, "SELECT isa('occupied')") == [(0,)]
    assert schemas(db) == ["main", "occupied", "meta"]


def test_activation_reports_failed_cleanup_without_claiming_attachment(db):
    def authorizer(op, arg1, arg2, database, source):
        if op in (sqlite3.SQLITE_CREATE_VIEW, sqlite3.SQLITE_DETACH):
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK

    db.set_authorizer(authorizer)
    with pytest.raises(sqlite3.DatabaseError, match="not authorized.*could not detach") as err:
        rows(db, "SELECT isa('meta')")
    assert err.value.sqlite_errorcode == sqlite3.SQLITE_AUTH
    db.set_authorizer(None)
    assert schemas(db) == ["main", "meta"]
    with pytest.raises(sqlite3.OperationalError, match="already in use"):
        rows(db, "SELECT isa('meta')")
    db.execute("DETACH meta")
    assert rows(db, "SELECT isa('meta')") == [(0,)]


ENV = "OMIT_INFOSCHEMA_AUTOACTIVATE"


@pytest.fixture
def set_startup_environment(monkeypatch):
    if sys.platform != "win32":
        def set_value(value):
            if value is None:
                monkeypatch.delenv(ENV, raising=False)
            else:
                monkeypatch.setenv(ENV, value)
        yield set_value
        return

    # Exercise process-wide changes from a Win32 host as well as an empty value.
    import ctypes
    from ctypes import wintypes

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    get_value = kernel.GetEnvironmentVariableW
    get_value.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD]
    get_value.restype = wintypes.DWORD
    update = kernel.SetEnvironmentVariableW
    update.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
    update.restype = wintypes.BOOL
    original = ctypes.create_unicode_buffer(32768)
    ctypes.set_last_error(0)
    size = get_value(ENV, original, len(original))
    saved = None if size == 0 and ctypes.get_last_error() == 203 else original.value

    def set_value(value):
        if not update(ENV, value):
            raise ctypes.WinError(ctypes.get_last_error())

    try:
        yield set_value
    finally:
        set_value(saved)


def test_autoactivation_at_each_open(open_db, set_startup_environment):
    omitted = os.environ.get("INFOSCHEMA_TEST_COMPILE_OMIT") == "1"
    set_startup_environment(None)
    first = open_db()
    set_startup_environment("0")
    opted_out = open_db()
    set_startup_environment("")
    third = open_db()
    assert schemas(opted_out) == ["main"]
    for handle in (first, third):
        assert schemas(handle) == (["main"] if omitted else ["main", "information_schema"])
        if not omitted:
            assert rows(handle, "SELECT * FROM information_schema.main_schema") == []
            assert companion_views(handle) == expected_views()
            assert rows(handle, 'SELECT * FROM information_schema."~config"') == [("hide_system", 1)]
            handle.execute("CREATE TABLE example(id INTEGER PRIMARY KEY AUTOINCREMENT, code UNIQUE)")
            assert rows(handle, "SELECT name FROM information_schema.tables") == [("example",)]
            assert rows(handle, "SELECT name FROM information_schema.indexes") == []
            assert rows(handle, "SELECT isa('metadata', 'app_')") == [(0,)]
            assert schemas(handle) == ["main", "information_schema"]
            assert rows(handle, "SELECT name FROM information_schema.databases") == [("main",), ("information_schema",)]
            assert rows(handle, "SELECT value FROM information_schema.stats WHERE name='databases'") == [(2,)]
    assert rows(opted_out, "SELECT isa()") == [(0,)]
    assert rows(opted_out, "SELECT narg FROM information_schema.functions WHERE name='isa' ORDER BY narg") == [
        (0,), (1,), (2,),
    ]
    assert rows(opted_out, "SELECT * FROM information_schema.main_schema") == []
    assert companion_views(opted_out) == expected_views()


def test_autoactivation_open_failure(open_db, tmp_path, set_startup_environment):
    bad = tmp_path / "not-a-database.db"
    bad.write_bytes(b"not a database header" * 25)
    set_startup_environment(None)
    if os.environ.get("INFOSCHEMA_TEST_COMPILE_OMIT") == "1":
        with closing(sqlite3.connect(bad)) as handle:
            assert schemas(handle) == ["main"]
        return
    with pytest.raises(sqlite3.DatabaseError, match="not a database") as error:
        sqlite3.connect(bad)
    assert error.value.sqlite_errorcode == sqlite3.SQLITE_NOTADB
    set_startup_environment("1")
    with closing(sqlite3.connect(bad)) as handle:
        assert schemas(handle) == ["main"]
    assert schemas(open_db()) == ["main"]


def test_autoactivation_with_readonly_main(sqlite_runtime, tmp_path, set_startup_environment):
    path = tmp_path / "readonly.db"
    set_startup_environment("1")
    with closing(sqlite3.connect(path)) as setup:
        setup.execute("CREATE TABLE example(value)")
    set_startup_environment(None)
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as handle:
        if os.environ.get("INFOSCHEMA_TEST_COMPILE_OMIT") == "1":
            assert rows(handle, "SELECT isa()") == [(0,)]
        assert rows(handle, "SELECT name FROM information_schema.main_schema") == [("example",)]
        with pytest.raises(sqlite3.OperationalError, match="readonly"):
            handle.execute("DROP TABLE example")


@pytest.mark.parametrize("outer", ["savepoint", "transaction"])
@pytest.mark.parametrize("finish", ["commit", "rollback"])
def test_activation_after_detach_with_caller_transaction(db, outer, finish):
    db.execute("CREATE TABLE example(x)")
    assert rows(db, "SELECT isa()") == [(0,)]
    db.execute("DETACH DATABASE information_schema")
    db.execute("SAVEPOINT browser" if outer == "savepoint" else "BEGIN")
    db.execute("INSERT INTO main.example VALUES (42)")
    assert rows(db, "SELECT isa() LIMIT 50 OFFSET 0") == [(0,)]
    assert db.in_transaction
    assert rows(db, "SELECT name FROM information_schema.main_schema") == [("example",)]
    db.execute("CREATE TABLE information_schema.caller_change(x)")
    if outer == "savepoint":
        if finish == "rollback":
            db.execute("ROLLBACK TO browser")
        db.execute("RELEASE browser")
    else:
        db.execute(finish)
    assert rows(db, "SELECT * FROM main.example") == ([(42,)] if finish == "commit" else [])
    assert companion_views(db) == expected_views()
    companion_tables = rows(db, "SELECT name FROM information_schema.sqlite_schema "
                                "WHERE type='table' ORDER BY name")
    expected_tables = [*COMPANION_TABLES]
    if finish == "commit":
        expected_tables.append("caller_change")
    assert companion_tables == [(name,) for name in sorted(expected_tables)]
    assert rows(db, 'SELECT * FROM information_schema."~config"') == [("hide_system", 1)]
    assert rows(db, "SELECT name FROM information_schema.main_schema") == [("example",)]
    db.execute("DETACH DATABASE information_schema")
    assert schemas(db) == ["main"]


@pytest.mark.parametrize("denied", [
    "~config", "~catalog", "~modules", "~pragmas", "~databases", "~indexes", "~stats",
    "~table_xinfo", "~tables_columns", "~views_columns", "compile_options",
])
def test_new_attachment_creation_failure_inside_savepoint(db, denied):
    db.execute("CREATE TABLE example(x)")
    db.execute("SAVEPOINT browser")
    db.execute("INSERT INTO example VALUES (42)")

    created = []

    def authorizer(op, arg1, arg2, database, source):
        if op in (sqlite3.SQLITE_CREATE_VTABLE, sqlite3.SQLITE_CREATE_VIEW) or (
            op == sqlite3.SQLITE_CREATE_TABLE and arg1 == "~config"
        ):
            if arg1 == denied:
                return sqlite3.SQLITE_DENY
            created.append(arg1)
        return sqlite3.SQLITE_OK

    db.set_authorizer(authorizer)
    with pytest.raises(sqlite3.DatabaseError, match="not authorized") as err:
        rows(db, "SELECT isa()")
    assert err.value.sqlite_errorcode == sqlite3.SQLITE_AUTH
    db.set_authorizer(None)
    assert schemas(db) == ["main"]
    assert db.in_transaction
    if denied in COMPANION_TABLES:
        assert created == list(COMPANION_TABLES[:COMPANION_TABLES.index(denied)])
    else:
        assert len(set(created)) == len(COMPANION_TABLES) + 6
        assert {*COMPANION_TABLES, "main_schema"} <= set(created)
    assert rows(db, "SELECT * FROM example") == [(42,)]
    db.execute("ROLLBACK TO browser")
    db.execute("RELEASE browser")
    assert rows(db, "SELECT * FROM example") == []
    assert rows(db, "SELECT isa()") == [(0,)]
    assert companion_views(db) == expected_views()
