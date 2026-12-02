from contracts import compare, declarations, rows


KEYS = (
    "sqlite_version", "source_id", "schema_version", "application_id", "user_version",
    "journal_mode", "database_count", "function_count", "collation_count", "module_count",
    "pragma_count", "compile_option_count", "table_count", "view_count", "index_count", "trigger_count",
)
OBJECTS = {"table_count": "is__tables", "view_count": "is__views", "index_count": "is__indexes", "trigger_count": "is__triggers"}


def test_statistics_schema_rows_and_types(db):
    assert declarations(db, "is__stats") == [("name", "", 0), ("value", "", 0)]
    measured = compare(db, "is__stats")
    assert tuple(key for key, _ in measured) == KEYS
    text = {"sqlite_version", "source_id", "journal_mode"}
    assert rows(db, "SELECT typeof(name),typeof(value) FROM is__stats") == [
        ("text", "text" if key in text else "integer") for key in KEYS
    ]
    assert rows(db, "SELECT rowid FROM is__stats") == [(n,) for n in range(1, 17)]
    assert rows(db, "SELECT name FROM is__stats WHERE name='database_count' AND value='1'") == []


def test_main_headers_and_connection_local_counts(omit_autoactivation, open_db, tmp_path):
    db, peer = [open_db(tmp_path / name) for name in ("main.db", "peer.db")]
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
    before = dict(compare(db, "is__stats"))
    peer_before = dict(compare(peer, "is__stats"))
    db.create_collation("STATS_LOCAL", lambda a, b: (a > b) - (a < b))
    for narg in (1, 2):
        db.create_function("stats_overload", narg, lambda *args: len(args))
    actual = dict(compare(db, "is__stats"))
    other = dict(compare(peer, "is__stats"))
    for handle, m, header in [(db, actual, (103, 201, 31, "wal", 2)),
                              (peer, other, (105, 203, 33, "delete", 1))]:
        assert tuple(m[k] for k in ("application_id", "user_version", "schema_version",
                                    "journal_mode", "database_count")) == header
        assert (m["sqlite_version"], m["source_id"]) == handle.execute(
            "SELECT sqlite_version(),sqlite_source_id()").fetchone()
        assert m["module_count"] == handle.execute("SELECT count(*) FROM pragma_module_list").fetchone()[0]
        assert m["function_count"] == handle.execute(
            "SELECT count(DISTINCT name) FROM pragma_function_list").fetchone()[0]
    assert actual["function_count"] == before["function_count"] + 1
    assert actual["collation_count"] == before["collation_count"] + 1
    assert rows(db, "SELECT narg FROM is__functions WHERE name='stats_overload'") == [(1,), (2,)]
    assert other == peer_before


def assert_object_counts(db, expected):
    detail = [db.execute(f"SELECT count(*) FROM {name}").fetchone()[0] for name in OBJECTS.values()]
    stats = dict(compare(db, "is__stats"))
    assert detail == [stats[key] for key in OBJECTS] == expected


def test_object_counts_and_rollback(catalog, open_db):
    assert_object_counts(open_db(), [0, 0, 0, 0])
    assert_object_counts(catalog, [2, 1, 2, 1])
    catalog.execute("SAVEPOINT objects")
    catalog.execute("CREATE TABLE main.extra(x)")
    catalog.execute("CREATE VIEW main.extra_view AS SELECT x FROM extra")
    catalog.execute("CREATE INDEX main.extra_index ON extra(x)")
    catalog.execute("CREATE TRIGGER main.extra_trigger AFTER INSERT ON extra BEGIN SELECT 1; END")
    assert_object_counts(catalog, [3, 2, 3, 2])
    catalog.execute("ROLLBACK TO objects")
    catalog.execute("RELEASE objects")
    assert_object_counts(catalog, [2, 1, 2, 1])


def test_measurements_survive_shortcut_shadowing(catalog):
    before = dict(compare(catalog, "is__stats"))
    for name in (*OBJECTS.values(), "is__functions", "is__modules", "is__collations", "is__pragmas", "is__compile_options", "is__databases"):
        catalog.execute(f"CREATE TEMP TABLE {name}(decoy)")
        assert rows(catalog, f"SELECT * FROM {name}") == []
    assert dict(compare(catalog, "is__stats")) == before
