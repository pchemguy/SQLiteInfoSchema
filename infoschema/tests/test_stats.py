import sqlite3

import pytest

from contracts import STATS_SQL_MODULES, compare, declarations, rows


KEYS = (
    "sqlite_version", "source_id", "schema_version", "application_id", "user_version",
    "journal_mode", "databases", "functions_distinct", "collations", "modules",
    "pragmas", "compile_options", "tables", "views", "indexes", "triggers",
)
OBJECTS = {"tables": "information_schema.tables", "views": "information_schema.views", "indexes": "information_schema.indexes", "triggers": "information_schema.triggers"}


def test_statistics_schema_rows_and_types(db):
    db.execute("SELECT isa()")
    assert declarations(db, "information_schema.~stats") == [
        ("name", "", 0), ("value", "", 0), ("schema", "TEXT", 1),
    ]
    measured = compare(db, "information_schema.stats")
    assert tuple(key for key, _ in measured) == KEYS
    text = {"sqlite_version", "source_id", "journal_mode"}
    assert rows(db, "SELECT typeof(name),typeof(value) FROM information_schema.stats") == [
        ("text", "text" if key in text else "integer") for key in KEYS
    ]
    assert rows(db, 'SELECT rowid FROM information_schema."~stats"') == [(n,) for n in range(1, 17)]
    assert rows(db, "SELECT name FROM information_schema.stats WHERE name='databases' AND value='1'") == []


def test_main_headers_and_connection_local_counts(omit_autoactivation, open_db, tmp_path):
    db, peer = [open_db(tmp_path / name) for name in ("main.db", "peer.db")]
    for handle in (db, peer):
        handle.execute("SELECT isa()")
    db.execute("ATTACH ? AS aux", (str(tmp_path / "attached.db"),))
    for handle, schema, app, user, version, mode in [
        (db, "main", 103, 201, 31, "wal"),
        (db, "aux", 104, 202, 32, "persist"),
        (peer, "main", 105, 203, 33, "delete"),
    ]:
        handle.execute(f"PRAGMA {schema}.application_id={app}")
        handle.execute(f"PRAGMA {schema}.user_version={user}")
        handle.execute(f"PRAGMA {schema}.schema_version={version}")
        assert handle.execute(f"PRAGMA {schema}.journal_mode={mode}").fetchone() == (mode,)
    before = dict(compare(db, "information_schema.stats"))
    peer_before = dict(compare(peer, "information_schema.stats"))
    db.create_collation("STATS_LOCAL", lambda a, b: (a > b) - (a < b))
    for narg in (1, 2):
        db.create_function("stats_overload", narg, lambda *args: len(args))
    actual = dict(compare(db, "information_schema.stats"))
    other = dict(compare(peer, "information_schema.stats"))
    for handle, m, header in [(db, actual, (103, 201, 31, "wal", 3)),
                              (peer, other, (105, 203, 33, "delete", 2))]:
        assert tuple(m[k] for k in ("application_id", "user_version", "schema_version",
                                    "journal_mode", "databases")) == header
        assert (m["sqlite_version"], m["source_id"]) == handle.execute(
            "SELECT sqlite_version(),sqlite_source_id()").fetchone()
        assert m["modules"] == handle.execute(
            "SELECT count(*) FROM information_schema.modules WHERE name NOT GLOB 'pragma_*'").fetchone()[0]
        assert m["functions_distinct"] == handle.execute(
            "SELECT count(DISTINCT name) FROM information_schema.functions").fetchone()[0]
    assert actual["functions_distinct"] == before["functions_distinct"] + 1
    assert actual["collations"] == before["collations"] + 1
    assert rows(db, "SELECT narg FROM information_schema.functions WHERE name='stats_overload'") == [(1,), (2,)]
    assert other == peer_before


def assert_object_counts(db, expected):
    db.execute("SELECT isa()")
    detail = [db.execute(f"SELECT count(*) FROM {name}").fetchone()[0] for name in OBJECTS.values()]
    stats = dict(compare(db, "information_schema.stats"))
    assert detail == [stats[key] for key in OBJECTS] == expected


def test_object_counts_and_rollback(catalog, open_db):
    assert_object_counts(open_db(), [0, 0, 0, 0])
    assert_object_counts(catalog, [2, 1, 1, 1])
    catalog.execute("SAVEPOINT objects")
    catalog.execute("CREATE TABLE main.extra(x)")
    catalog.execute("CREATE VIEW main.extra_view AS SELECT x FROM extra")
    catalog.execute("CREATE INDEX main.extra_index ON extra(x)")
    catalog.execute("CREATE TRIGGER main.extra_trigger AFTER INSERT ON extra BEGIN SELECT 1; END")
    assert_object_counts(catalog, [3, 2, 2, 2])
    catalog.execute("ROLLBACK TO objects")
    catalog.execute("RELEASE objects")
    assert_object_counts(catalog, [2, 1, 1, 1])


def test_measurements_ignore_application_tables_with_matching_names(catalog):
    catalog.execute("SELECT isa()")
    before = dict(compare(catalog, "information_schema.stats"))
    catalog.execute("CREATE TEMP TABLE indexes(decoy)")
    catalog.execute("INSERT INTO temp.indexes VALUES (1), (2), (3)")
    assert dict(compare(catalog, "information_schema.stats")) == before


@pytest.mark.parametrize("trusted", [0, 1])
@pytest.mark.parametrize("denied", ["~indexes", "~config"])
def test_companion_stats_count_live_helpers(omit_autoactivation, catalog, trusted, denied):
    catalog.execute(f"PRAGMA trusted_schema={trusted}")
    assert rows(catalog, "SELECT isa('metadata', 'app_')") == [(0,)]
    catalog.executescript("""
        PRAGMA main.user_version=11;
        PRAGMA aux.user_version=22;
        CREATE TABLE aux.owned(id INTEGER PRIMARY KEY AUTOINCREMENT, code UNIQUE);
        CREATE TABLE aux.extra(value);
        CREATE INDEX aux.extra_index ON extra(value);
        CREATE TABLE aux."~config"(property, value);
        INSERT INTO aux."~config" VALUES ('hide_system', 0);
        CREATE VIRTUAL TABLE temp.independent USING infoschema_helper(NULL, 'stats');
    """)
    public = "SELECT * FROM metadata.app_stats"
    helper = 'SELECT * FROM metadata."~stats"(?)'
    independent = rows(catalog, "SELECT * FROM temp.independent")
    for hide_system in (1, 0, 1):
        catalog.execute('INSERT INTO metadata."~config" VALUES (\'hide_system\', ?)', (hide_system,))
        extra = 1 - hide_system
        for schema, version, table_count, index_count in (("main", 11, 2, 1), ("aux", 22, 4, 2)):
            measured = rows(catalog, helper, (schema,))
            assert tuple(key for key, _ in measured) == KEYS
            actual = dict(measured)
            assert actual["user_version"] == version
            for kind in OBJECTS:
                count, = rows(catalog, f'SELECT count(*) FROM metadata."~{kind}"(?)', (schema,))[0]
                assert actual[kind] == count
            assert (actual["tables"], actual["indexes"]) == (table_count + extra, index_count + extra)
            if schema == "main":
                assert rows(catalog, public) == measured
    assert rows(catalog, "SELECT * FROM temp.independent") == independent

    def authorizer(action, name, column, database, source):
        if action == sqlite3.SQLITE_READ and database == "metadata" and name == denied:
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK

    catalog.set_authorizer(authorizer)
    with pytest.raises(sqlite3.DatabaseError):
        rows(catalog, public)
    catalog.set_authorizer(None)
    assert rows(catalog, public) == rows(catalog, helper, ("main",))


def test_named_stats_schema_arguments_and_native_measurements(omit_autoactivation, open_db, tmp_path):
    db = open_db(tmp_path / "main.db")
    db.execute("ATTACH ? AS aux", (str(tmp_path / "attached.db"),))
    db.executescript("""
        CREATE TABLE main.widget(id INTEGER PRIMARY KEY AUTOINCREMENT, code TEXT UNIQUE);
        CREATE VIEW main.widget_view AS SELECT code FROM widget;
        CREATE TABLE aux.items(value);
        CREATE INDEX aux.items_index ON items(value);
        CREATE TRIGGER aux.items_trigger AFTER INSERT ON items BEGIN SELECT 1; END;
        CREATE TEMP TABLE scratch(value);
        ATTACH ':memory:' AS " quoted "" schema ";
        CREATE TABLE " quoted "" schema ".quoted_table(value);
        PRAGMA main.application_id=103;
        PRAGMA main.user_version=201;
        PRAGMA aux.application_id=104;
        PRAGMA aux.user_version=202;
        PRAGMA " quoted "" schema ".user_version=203;
        PRAGMA main.journal_mode=wal;
        PRAGMA aux.journal_mode=persist;
        CREATE VIRTUAL TABLE main.named_stats USING infoschema_helper(NULL, 'stats');
        CREATE VIRTUAL TABLE main.aux_stats USING infoschema_helper(aux, 'stats');
    """)
    db.create_collation("STATS_LOCAL", lambda a, b: (a > b) - (a < b))
    for narg in (1, 2):
        db.create_function("stats_overload", narg, lambda *args: len(args))

    registry = set(rows(db, "PRAGMA module_list"))
    assert registry.isdisjoint(STATS_SQL_MODULES)
    initial_stats = rows(db, "SELECT * FROM main.named_stats")
    registry.update(STATS_SQL_MODULES)
    assert set(rows(db, "PRAGMA module_list")) == registry
    inventory = {
        "databases": len(rows(db, "PRAGMA database_list")),
        "functions_distinct": len({row[0] for row in rows(db, "PRAGMA function_list")}),
        "collations": len(rows(db, "PRAGMA collation_list")),
        "modules": sum(not name.startswith("pragma_") for name, in registry),
        "pragmas": len(rows(db, "PRAGMA pragma_list")),
        "compile_options": len(rows(db, "PRAGMA compile_options")),
    }

    def expected(schema):
        quoted = '"' + schema.replace('"', '""') + '"'
        sqlite_version, source_id = rows(db, "SELECT sqlite_version(), sqlite_source_id()")[0]
        measurement = {"sqlite_version": sqlite_version, "source_id": source_id, **inventory}
        for name in ("schema_version", "application_id", "user_version", "journal_mode"):
            measurement[name] = rows(db, f"PRAGMA {quoted}.{name}")[0][0]
        for key, kind in zip(OBJECTS, ("table", "view", "index", "trigger")):
            internal_filter = " AND name NOT GLOB 'sqlite_*'" if kind in ("table", "index") else ""
            measurement[key] = rows(
                db, f"SELECT count(*) FROM {quoted}.sqlite_schema WHERE type=?{internal_filter}", (kind,)
            )[0][0]
        return [(key, measurement[key]) for key in KEYS]

    main = expected("main")
    assert initial_stats == main
    assert rows(db, "SELECT * FROM main.named_stats()") == main
    for arg in (None, "", "  ", "main", "aux", "temp", ' quoted " schema '):
        schema = arg if arg and arg.strip() else "main"
        cursor = db.execute("SELECT * FROM main.named_stats(?)", (arg,))
        assert tuple(col[0] for col in cursor.description) == ("name", "value")
        assert cursor.fetchall() == expected(schema)
    assert rows(db, "SELECT * FROM main.aux_stats()") == expected("aux")
    assert rows(db, "SELECT * FROM main.aux_stats(NULL)") == main
    assert rows(db, "SELECT * FROM main.named_stats WHERE schema = ?", ("aux",)) == expected("aux")
    assert rows(db, "SELECT DISTINCT schema FROM main.named_stats('aux')") == [("aux",)]
    assert set(rows(db, "PRAGMA module_list")) == registry
    assert declarations(db, "named_stats") == [
        ("name", "", 0), ("value", "", 0), ("schema", "TEXT", 1)
    ]

    assert rows(db, """
        WITH requested(schema) AS (VALUES ('main'), ('aux'))
        SELECT requested.schema, stats.value
        FROM requested JOIN main.named_stats(requested.schema) AS stats
        WHERE stats.name='user_version' ORDER BY requested.schema
    """) == [("aux", 202), ("main", 201)]
    for invalid in ("missing_schema", "aux\x00main", 1, b"aux"):
        with pytest.raises(sqlite3.OperationalError):
            rows(db, "SELECT * FROM main.named_stats(?)", (invalid,))
    with pytest.raises(sqlite3.OperationalError, match="too many arguments"):
        rows(db, "SELECT * FROM main.named_stats('main', 'aux')")


def test_native_stats_read_errors_and_rollback(omit_autoactivation, catalog):
    catalog.execute("CREATE VIRTUAL TABLE main.native_stats USING infoschema_helper(NULL, 'stats')")
    sql = "SELECT * FROM main.native_stats('aux')"
    original = dict(rows(catalog, sql))

    for denied in ("user_version", "journal_mode"):
        def authorizer(action, name, argument, database, source):
            if action == sqlite3.SQLITE_PRAGMA and name == denied and database == "aux":
                return sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK

        catalog.set_authorizer(authorizer)
        with pytest.raises(sqlite3.DatabaseError) as error:
            rows(catalog, sql)
        assert error.value.sqlite_errorcode == sqlite3.SQLITE_AUTH
        catalog.set_authorizer(None)
        assert dict(rows(catalog, sql)) == original

    catalog.execute("SAVEPOINT stats")
    catalog.execute("CREATE TABLE aux.staged(value)")
    catalog.execute("PRAGMA aux.user_version=42")
    changed = dict(rows(catalog, sql))
    assert changed["tables"] == original["tables"] + 1
    assert changed["user_version"] == 42
    catalog.execute("ROLLBACK TO stats")
    catalog.execute("RELEASE stats")
    assert dict(rows(catalog, sql)) == original
