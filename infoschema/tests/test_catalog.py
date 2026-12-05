import sqlite3

import pytest

from contracts import assert_rows, compare, declarations, rows


RELATION_DECLARATIONS = [
    ("name", "TEXT", 0), ("type", "TEXT", 0), ("ncol", "INTEGER", 0),
    ("wr", "INTEGER", 0), ("strict", "INTEGER", 0), ("sql", "TEXT", 0),
]


def test_main_catalog_projection_and_rowids(catalog):
    catalog.execute("SELECT isa()")
    names = ("rowid", "type", "name", "tbl_name", "sql")
    assert declarations(catalog, "information_schema.main_schema") == [
        (name, "INTEGER" if name == "rowid" else "TEXT", 0) for name in names
    ]
    listed = compare(catalog, "information_schema.main_schema")
    assert [(kind, name) for _, kind, name, _, _ in listed] == [
        ("index", "idx_widget_code"),
        ("index", "sqlite_autoindex_widget_1"),
        ("table", "sqliteXdemo"),
        ("table", "sqlite_sequence"),
        ("table", "widget"),
        ("trigger", "widget_change"),
        ("view", "widget_view"),
    ]
    catalog.execute("PRAGMA trusted_schema=OFF")
    assert rows(catalog, "SELECT isa()") == [(0,)]
    assert rows(catalog, "SELECT * FROM information_schema.main_schema") == listed
    assert rows(catalog, "SELECT DISTINCT typeof(rowid), typeof(type), typeof(name), "
                         "typeof(tbl_name), typeof(sql) FROM information_schema.main_schema ORDER BY 5") == [
        ("integer", "text", "text", "text", "null"),
        ("integer", "text", "text", "text", "text"),
    ]

    index_id, = rows(catalog, "SELECT rowid FROM main.sqlite_schema WHERE name='idx_widget_code'")[0]
    assert index_id != 1
    assert rows(catalog, "SELECT s.* FROM information_schema.main_schema AS s WHERE s.rowid=?", (index_id,)) == listed[:1]
    assert rows(catalog, "SELECT * FROM information_schema.main_schema ORDER BY rowid DESC") == sorted(
        listed, key=lambda row: row[0], reverse=True
    )
    assert rows(catalog, "SELECT s.name, m.name FROM information_schema.main_schema AS s "
                         "JOIN main.sqlite_schema AS m ON m.rowid=s.rowid "
                         "ORDER BY s.type, s.tbl_name, s.name") == [(row[2], row[2]) for row in listed]


def test_main_catalog_transaction(db):
    db.execute("SELECT isa()")
    assert compare(db, "information_schema.main_schema") == []
    db.execute("SAVEPOINT ddl")
    db.execute("CREATE TABLE main.pending(id)")
    assert [row[2] for row in compare(db, "information_schema.main_schema")] == ["pending"]
    db.execute("ROLLBACK TO ddl")
    db.execute("RELEASE ddl")
    assert compare(db, "information_schema.main_schema") == []


def test_main_catalog_name_precedence(catalog):
    catalog.execute("SELECT isa()")
    expected = compare(catalog, "information_schema.main_schema")
    catalog.execute("CREATE TEMP TABLE main_schema(value)")
    catalog.execute("INSERT INTO temp.main_schema VALUES ('application row')")
    assert rows(catalog, "SELECT * FROM main_schema") == [("application row",)]
    assert compare(catalog, "information_schema.main_schema") == expected


def test_empty_tables(db):
    db.execute("SELECT isa()")
    assert compare(db, "information_schema.tables") == []


def test_main_tables(catalog):
    catalog.execute("SELECT isa()")
    assert declarations(catalog, "information_schema.tables") == RELATION_DECLARATIONS
    listed = compare(catalog, "information_schema.tables")
    assert [r[0] for r in listed] == ["sqliteXdemo", "widget"]
    assert listed[1] == (
        "widget", "table", 2, 0, 0, "CREATE TABLE widget(id INTEGER PRIMARY KEY AUTOINCREMENT, code TEXT UNIQUE)",
    )
    assert rows(catalog, "SELECT name FROM main.sqlite_schema WHERE name='sqlite_sequence'")


def test_main_views_and_transaction(catalog):
    catalog.execute("SELECT isa()")
    catalog.execute("SELECT * FROM main.widget_view LIMIT 0")
    assert declarations(catalog, "information_schema.views") == RELATION_DECLARATIONS
    expected = {name: compare(catalog, name) for name in ("information_schema.tables", "information_schema.views")}
    assert expected["information_schema.views"] == [
        ("widget_view", "view", 1, 0, 0, "CREATE VIEW widget_view AS SELECT code FROM widget"),
    ]
    assert "temp_code" not in repr(expected) and "aux_code" not in repr(expected)
    catalog.execute("SAVEPOINT ddl")
    catalog.execute("CREATE TABLE main.pending(id)")
    catalog.execute("CREATE VIEW main.pending_view AS SELECT id FROM pending")
    assert "pending" in [row[0] for row in compare(catalog, "information_schema.tables")]
    assert "pending_view" in [row[0] for row in compare(catalog, "information_schema.views")]
    catalog.execute("ROLLBACK TO ddl")
    catalog.execute("RELEASE ddl")
    # Resolve the main view again after rollback clears its cached columns.
    catalog.execute("SELECT * FROM main.widget_view LIMIT 0")
    for name in expected:
        assert compare(catalog, name) == expected[name]


@pytest.mark.parametrize("trusted", [0, 1])
@pytest.mark.parametrize("alias,prefix", [("information_schema", ""), ("metadata", "app_")])
def test_companion_relation_metadata(omit_autoactivation, db, trusted, alias, prefix):
    db.execute(f"PRAGMA trusted_schema={trusted}")
    assert rows(db, "SELECT isa(?,?)", (alias, prefix)) == [(0,)]
    db.executescript('''
        CREATE TABLE main.t(id INTEGER PRIMARY KEY AUTOINCREMENT);
        CREATE VIEW main.v AS SELECT id FROM t;
        ATTACH ':memory:' AS "Aux ""quoted""";
        CREATE TABLE "Aux ""quoted""".t(
            id INTEGER PRIMARY KEY, label TEXT GENERATED ALWAYS AS (id)
        ) STRICT, WITHOUT ROWID;
        CREATE TABLE "Aux ""quoted""".auto(id INTEGER PRIMARY KEY AUTOINCREMENT);
        CREATE VIEW "Aux ""quoted""".v AS SELECT id, label FROM t;
        CREATE TABLE "Aux ""quoted"""."~config"(property, value);
        INSERT INTO "Aux ""quoted"""."~config" VALUES ('hide_system', 0);
        CREATE TABLE main.pragma_table_list(schema, name, type, ncol, wr, strict);
        CREATE TEMP TABLE pragma_table_list(schema, name, type, ncol, wr, strict);
        CREATE VIRTUAL TABLE temp.named_tables USING infoschema_helper(main, tables);
        CREATE VIRTUAL TABLE temp.named_views USING infoschema_helper(main, views);
    ''')
    declaration = RELATION_DECLARATIONS + [("schema", "TEXT", 1)]
    tables = f'{alias}."~tables"'
    views = f'{alias}."~views"'
    assert declarations(db, f"{alias}.~tables") == declaration
    assert declarations(db, f"{alias}.~views") == declaration
    target = 'aux "quoted"'
    catalog_sql = dict(rows(db, 'SELECT name, sql FROM "Aux ""quoted""".sqlite_schema'))
    table_rows = [
        ("auto", "table", 1, 0, 0, catalog_sql["auto"]),
        ("t", "table", 2, 1, 1, catalog_sql["t"]),
        ("~config", "table", 2, 0, 0, catalog_sql["~config"]),
    ]
    view_metadata = {
        name: (kind, ncol, wr, strict)
        for _, name, kind, ncol, wr, strict in rows(db, 'PRAGMA "Aux ""quoted""".table_list')
        if kind == "view"
    }
    view_row = ("v", *view_metadata["v"], catalog_sql["v"])
    assert rows(db, f"SELECT * FROM {tables}(?)", (target,)) == table_rows
    assert rows(db, f"SELECT * FROM {views} WHERE schema=?", (target,)) == [view_row]
    assert rows(db, f"SELECT DISTINCT schema FROM {views}(?)", (target,)) == [(target,)]
    assert rows(db, f"SELECT * FROM {tables}(?) UNION ALL SELECT * FROM {views}(?)",
                (target, target)) == table_rows + [view_row]

    for name, helper in (("tables", tables), ("views", views)):
        public = f"{alias}.{prefix}{name}"
        assert declarations(db, public) == RELATION_DECLARATIONS
        assert rows(db, f"SELECT * FROM {public}") == rows(db, f"SELECT * FROM {helper} ORDER BY name")
        assert rows(db, f"SELECT * FROM temp.named_{name}") == rows(db, f"SELECT name,sql FROM {public}")

    config = f'{alias}."~config"'
    db.execute(f"INSERT INTO {config} VALUES ('hide_system', 0)")
    assert rows(db, f"SELECT name FROM {tables}(?)", (target,)) == [
        ("auto",), ("sqlite_sequence",), ("t",), ("~config",),
    ]
    counts = dict(rows(db, f'SELECT * FROM {alias}."~stats"(?)', (target,)))
    assert (counts["tables"], counts["views"]) == (4, 1)
    db.execute(f"DELETE FROM {config} WHERE property='hide_system'")
    assert rows(db, f"SELECT * FROM {tables}(?)", (target,)) == table_rows
    counts = dict(rows(db, f'SELECT * FROM {alias}."~stats"(?)', (target,)))
    assert (counts["tables"], counts["views"]) == (3, 1)

    for denied in (sqlite3.SQLITE_PRAGMA, sqlite3.SQLITE_READ):
        def authorizer(action, subject, column, schema, source):
            if action == denied and (
                (action == sqlite3.SQLITE_PRAGMA and subject == "table_list") or
                (action == sqlite3.SQLITE_READ and schema == 'Aux "quoted"' and
                 subject in {"sqlite_master", "sqlite_schema"})
            ):
                return sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK

        db.set_authorizer(authorizer)
        try:
            with pytest.raises(sqlite3.DatabaseError) as error:
                rows(db, f"SELECT * FROM {views}(?)", (target,))
            assert error.value.sqlite_errorcode == sqlite3.SQLITE_AUTH
        finally:
            db.set_authorizer(None)
        assert rows(db, f"SELECT * FROM {views}(?)", (target,)) == [view_row]

    rows(db, 'SELECT * FROM "Aux ""quoted""".v LIMIT 0')
    resolved_view_row = ("v", "view", 2, 0, 0, catalog_sql["v"])
    assert rows(db, f"SELECT * FROM {views}(?)", (target,)) == [resolved_view_row]

    def deny_config(action, subject, column, schema, source):
        if action == sqlite3.SQLITE_READ and subject == "~config" and schema == alias:
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK

    # View metadata and view column listings can run without reading the config table.
    db.set_authorizer(deny_config)
    try:
        assert rows(db, f"SELECT * FROM {views}(?)", (target,)) == [resolved_view_row]
        assert rows(db, f'SELECT view_name FROM {alias}."~views_columns"(?)', (target,)) == [
            ("v",), ("v",),
        ]
        assert rows(db, f"SELECT name FROM {alias}.{prefix}views") == [("v",)]
        assert rows(db, f"SELECT view_name FROM {alias}.{prefix}views_columns") == [("v",)]
        with pytest.raises(sqlite3.DatabaseError) as error:
            rows(db, f"SELECT * FROM {tables}(?)", (target,))
        assert error.value.sqlite_errorcode == sqlite3.SQLITE_AUTH
    finally:
        db.set_authorizer(None)


def test_companion_reports_virtual_and_shadow_tables(db):
    db.execute("SELECT isa()")
    if ("fts5",) not in rows(db, "PRAGMA module_list"):
        pytest.skip("FTS5 is unavailable in this SQLite build")
    db.executescript("CREATE TABLE ordinary(value); CREATE VIRTUAL TABLE docs USING fts5(body);")
    result = rows(db, 'SELECT type,name,ncol FROM information_schema."~tables"')
    assert result == [
        ("shadow", "docs_config", 2), ("shadow", "docs_content", 2),
        ("shadow", "docs_data", 2), ("shadow", "docs_docsize", 2),
        ("shadow", "docs_idx", 3), ("table", "ordinary", 1), ("virtual", "docs", 3),
    ]
    assert rows(db, "SELECT type,name,ncol FROM information_schema.tables") == sorted(
        result, key=lambda row: row[1]
    )


@pytest.mark.parametrize("trusted", [0, 1])
@pytest.mark.parametrize("alias,prefix", [("information_schema", ""), ("metadata", "app_")])
def test_companion_table_xinfo(omit_autoactivation, db, trusted, alias, prefix):
    db.execute(f"PRAGMA trusted_schema={trusted}")
    assert rows(db, "SELECT isa(?,?)", (alias, prefix)) == [(0,)]
    db.executescript('''
        CREATE TABLE main.widget(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT NOT NULL DEFAULT 'abc',
            folded TEXT GENERATED ALWAYS AS (lower(code)),
            size INT GENERATED ALWAYS AS (length(code)) STORED
        );
        CREATE TEMP TABLE widget(temp_col);
        CREATE VIEW main.widget_view AS SELECT code FROM widget;
        ATTACH ':memory:' AS "Aux ""quoted""";
        CREATE TABLE "Aux ""quoted""".widget(aux_col, extra TEXT);
        CREATE TABLE "Aux ""quoted"""."O'Brien ""table"""(quoted_col);
    ''')

    helper = f'{alias}."~table_xinfo"'
    query = f"SELECT * FROM {helper}(?,?)"
    columns = ("cid", "name", "type", "notnull", "dflt_value", "pk", "hidden")
    cases = [
        ("main", "widget", "PRAGMA main.table_xinfo('widget')"),
        ("temp", "widget", "PRAGMA temp.table_xinfo('widget')"),
        ('aux "quoted"', "widget", 'PRAGMA "Aux ""quoted""".table_xinfo(\'widget\')'),
        ('Aux "quoted"', 'O\'Brien "table"', 'PRAGMA "Aux ""quoted""".table_xinfo(\'O\'\'Brien "table"\')'),
        ("main", "widget_view", "PRAGMA main.table_xinfo('widget_view')"),
        ("main", "sqlite_sequence", "PRAGMA main.table_xinfo('sqlite_sequence')"),
        (alias, "~table_xinfo", f"PRAGMA {alias}.table_xinfo('~table_xinfo')"),
        ("main", "absent", "PRAGMA main.table_xinfo('absent')"),
    ]
    if ("fts5",) in rows(db, "PRAGMA module_list"):
        db.execute("CREATE VIRTUAL TABLE main.docs USING fts5(body)")
        cases.append(("main", "docs", "PRAGMA main.table_xinfo('docs')"))

    for schema, table, pragma in cases:
        native = db.execute(pragma)
        actual = db.execute(query, (schema, table))
        assert tuple(field[0] for field in actual.description) == columns
        assert tuple(field[0] for field in native.description) == columns
        expected = native.fetchall()
        result = actual.fetchall()
        assert result == expected
        assert [tuple(map(type, row)) for row in result] == [
            tuple(map(type, row)) for row in expected
        ]

    assert [row[6] for row in rows(db, query, ("main", "widget"))] == [0, 0, 2, 3]
    assert [row[6] for row in rows(db, query, (alias, "~table_xinfo"))][-2:] == [1, 1]

    main_schema = rows(db, "PRAGMA main.table_xinfo('sqlite_schema')")
    temp_schema = rows(db, "PRAGMA temp.table_xinfo('sqlite_schema')")
    assert rows(db, f"SELECT * FROM {helper}") == main_schema
    assert rows(db, f"SELECT * FROM {helper}()") == main_schema
    assert rows(db, f"SELECT * FROM {helper}(?)", ("temp",)) == temp_schema
    assert rows(db, f'SELECT DISTINCT schema, "table" FROM {helper}(?)', ("temp",)) == [
        ("temp", "sqlite_schema"),
    ]
    for arg in (None, "", " \t\n"):
        assert rows(db, f"SELECT * FROM {helper}(?)", (arg,)) == main_schema
        assert rows(db, query, (arg, arg)) == main_schema
        assert rows(db, query, ("temp", arg)) == temp_schema
    assert rows(db, f"SELECT * FROM {helper} WHERE schema=?", ("temp",)) == temp_schema
    assert rows(db, f'SELECT * FROM {helper} WHERE "table"=?', ("",)) == main_schema
    assert rows(db, f'SELECT DISTINCT schema, "table" FROM {helper}(NULL, \'\')') == [
        ("main", "sqlite_schema"),
    ]
    db.execute(
        "CREATE VIRTUAL TABLE temp.temp_columns USING infoschema_helper(temp, 'table_xinfo')"
    )
    assert rows(db, "SELECT DISTINCT schema, \"table\" FROM temp.temp_columns") == [
        ("temp", "sqlite_schema"),
    ]

    default = rows(db, "PRAGMA main.table_xinfo('widget')")
    for arg in (None, "", " \t\n", "main"):
        assert rows(db, query, (arg, "widget")) == default
    assert rows(db, f'SELECT * FROM {helper} WHERE "table"=?', ("widget",)) == default
    db.execute(f'CREATE VIEW {alias}.columns_for_widget AS SELECT * FROM "~table_xinfo"(NULL, \'widget\')')
    assert rows(db, f"SELECT * FROM {alias}.columns_for_widget") == default

    sql = f'''
        WITH targets(pos, schema, tbl) AS (VALUES(1, 'main', 'widget'), (2, 'temp', 'widget'))
        SELECT x.schema, x."table", x.name
        FROM targets AS t JOIN {helper}(t.schema, t.tbl) AS x
        ORDER BY t.pos, x.cid
    '''
    assert rows(db, sql) == [
        ("main", "widget", "id"), ("main", "widget", "code"), ("main", "widget", "folded"),
        ("main", "widget", "size"), ("temp", "widget", "temp_col"),
    ]


def test_table_xinfo_errors_and_authorizer(db):
    db.execute("SELECT isa()")
    db.execute("CREATE TABLE widget(id)")
    helper = 'information_schema."~table_xinfo"'
    query = f"SELECT * FROM {helper}(?,?)"
    for args in ((0, "widget"), ("mai\0n", "widget"), ("missing", "widget"),
                 ("main", 1), ("main", b"widget"), ("main", "wid\0get")):
        with pytest.raises(sqlite3.DatabaseError):
            rows(db, query, args)
    with pytest.raises(sqlite3.DatabaseError):
        rows(db, f"SELECT * FROM {helper}('missing')")
    with pytest.raises(sqlite3.OperationalError):
        db.execute(f"INSERT INTO {helper}(name) VALUES ('modified')")

    def authorize(action, subject, argument, database, source):
        if (action, subject, argument, database) == (
            sqlite3.SQLITE_PRAGMA, "table_xinfo", "widget", "main"
        ):
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK

    db.set_authorizer(authorize)
    try:
        with pytest.raises(sqlite3.DatabaseError) as error:
            rows(db, query, ("main", "widget"))
        assert error.value.sqlite_errorcode == sqlite3.SQLITE_AUTH
    finally:
        db.set_authorizer(None)
    assert rows(db, query, ("main", "widget")) == rows(db, "PRAGMA main.table_xinfo('widget')")


@pytest.mark.parametrize("trusted", [0, 1])
@pytest.mark.parametrize("alias,prefix", [("information_schema", ""), ("metadata", "app_")])
def test_companion_relation_columns(omit_autoactivation, db, trusted, alias, prefix):
    db.execute(f"PRAGMA trusted_schema={trusted}")
    db.execute("SELECT isa(?,?)", (alias, prefix))
    listings = ("tables", "views")
    for listing in listings:
        assert rows(db, f'SELECT * FROM {alias}."~{listing}_columns"()') == []

    db.executescript('''
        CREATE TABLE main.widget(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            generated TEXT AS (id || '_value') STORED
        );
        CREATE VIEW main.projection AS SELECT id FROM widget;
        CREATE TEMP TABLE widget(temp_col TEXT DEFAULT 'temp');
        CREATE TEMP VIEW projection AS SELECT temp_col FROM widget;
        CREATE TEMP TABLE "~tables"(other);
        CREATE TEMP TABLE "~views"(other);
        CREATE TEMP TABLE "~table_xinfo"(other);
        ATTACH ':memory:' AS "Aux ""quoted""";
        CREATE TABLE "Aux ""quoted""".widget(aux_col TEXT NOT NULL DEFAULT 'aux');
        CREATE TABLE "Aux ""quoted"""."O'Brien"(quoted_col);
        CREATE VIEW "Aux ""quoted""".projection AS SELECT aux_col FROM widget;
    ''')
    has_fts5 = ("fts5",) in rows(db, "PRAGMA module_list")
    if has_fts5:
        db.execute("CREATE VIRTUAL TABLE main.docs USING fts5(body)")

    def native_columns(listing, schema):
        qualified = '"' + schema.replace('"', '""') + '"'
        relation_names = rows(db, f'SELECT name FROM {alias}."~{listing}"(?)', (schema,))
        expected = []
        for name, in relation_names:
            literal = "'" + name.replace("'", "''") + "'"
            metadata = rows(db, f"PRAGMA {qualified}.table_xinfo({literal})")
            expected.extend((name, *column) for column in metadata)
        return expected

    for listing in listings:
        name = listing + "_columns"
        helper = f'{alias}."~{name}"'
        owner = listing[:-1] + "_name"
        columns = (owner, "cid", "name", "type", "notnull", "dflt_value", "pk", "hidden")
        assert declarations(db, f"{alias}.~{name}") == [
            (column, kind, 0) for column, kind in zip(columns, (
                "TEXT", "INTEGER", "TEXT", "TEXT", "INTEGER", "TEXT", "INTEGER", "INTEGER"
            ))
        ] + [("schema", "TEXT", 1)]
        for schema in ("main", "temp", 'aux "quoted"'):
            result = db.execute(f"SELECT * FROM {helper}(?)", (schema,))
            assert tuple(field[0] for field in result.description) == columns
            actual = result.fetchall()
            expected = native_columns(listing, schema)
            assert actual
            assert_rows(name, actual, expected)
            assert sorted((r[0], r[1], tuple(map(type, r))) for r in actual) == sorted(
                (r[0], r[1], tuple(map(type, r))) for r in expected
            )
            assert rows(db, f"SELECT DISTINCT schema FROM {helper} WHERE schema=?", (schema,)) == [
                (schema,),
            ]
        expected = native_columns(listing, "main")
        assert_rows(name, rows(db, f"SELECT * FROM {helper}"), expected)
        for arg in (None, "", " \t"):
            assert_rows(name, rows(db, f"SELECT * FROM {helper}(?)", (arg,)), expected)
        assert_rows(name, rows(db, f"SELECT * FROM {alias}.{prefix}{name}"), expected)

    tables = f'{alias}."~tables_columns"'
    assert rows(db, f"SELECT hidden FROM {tables} WHERE table_name='widget' AND name='generated'") == [(3,)]
    if has_fts5:
        assert rows(db, f"SELECT DISTINCT hidden FROM {tables} WHERE table_name='docs' AND hidden=1") == [(1,)]
    assert rows(db, f"SELECT * FROM {tables} WHERE table_name='sqlite_sequence'") == []
    db.execute(f"UPDATE {alias}.\"~config\" SET value=0 WHERE property='hide_system'")
    assert [row[2] for row in rows(
        db, f"SELECT * FROM {tables} WHERE table_name='sqlite_sequence' ORDER BY cid"
    )] == ["name", "seq"]
    for listing in listings:
        name = listing + "_columns"
        assert_rows(name, rows(db, f"SELECT * FROM {alias}.{prefix}{name}"), native_columns(listing, "main"))


def test_relation_column_listing_errors_and_recovery(db):
    db.execute("SELECT isa()")
    db.executescript("CREATE TABLE widget(id); CREATE VIEW projection AS SELECT id FROM widget;")

    for listing, relation in (("tables", "widget"), ("views", "projection")):
        helper = f'information_schema."~{listing}_columns"'
        for schema in ("missing", "mai\0n", 1):
            with pytest.raises(sqlite3.DatabaseError):
                rows(db, f"SELECT * FROM {helper}(?)", (schema,))
        with pytest.raises(sqlite3.DatabaseError, match="require the active companion"):
            db.execute(f"CREATE VIRTUAL TABLE temp.bad USING infoschema_helper(NULL, '{listing}_columns')")

        def authorize(action, subject, argument, database, source):
            if (action, subject, argument, database) == (
                sqlite3.SQLITE_PRAGMA, "table_xinfo", relation, "main"
            ):
                return sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK

        db.set_authorizer(authorize)
        try:
            with pytest.raises(sqlite3.DatabaseError) as error:
                rows(db, f"SELECT * FROM {helper}")
            assert error.value.sqlite_errorcode == sqlite3.SQLITE_AUTH
        finally:
            db.set_authorizer(None)
        assert rows(db, f"SELECT name FROM {helper}") == [("id",)]


def test_table_scan_positions(catalog):
    catalog.execute("SELECT isa()")
    sql = 'SELECT rowid,name FROM information_schema."~tables"'
    expected = [(1, "sqliteXdemo"), (2, "widget")]
    assert rows(catalog, sql) == expected
    assert rows(catalog, sql + " WHERE name='widget'") == expected[1:]
    assert rows(catalog, 'SELECT a.name,b.name FROM information_schema."~tables" a '
                         'JOIN information_schema."~tables" b ON b.rowid=a.rowid ORDER BY a.rowid') == [
        (n, n) for _, n in expected
    ]
    first, second = catalog.execute(sql), catalog.execute(sql)
    assert first.fetchone() == second.fetchone() == expected[0]
    first.close()
    assert second.fetchall() == expected[1:]
    second.close()
    assert rows(catalog, sql) == expected


def test_explicit_and_automatic_indexes(catalog):
    catalog.execute("SELECT isa()")
    assert declarations(catalog, "information_schema.indexes") == [(n, "TEXT", 0) for n in ("name", "tbl_name", "sql")]
    catalog.execute("CREATE INDEX sqliteXcode ON sqliteXdemo(id)")
    assert compare(catalog, "information_schema.indexes") == [
        ("sqliteXcode", "sqliteXdemo", "CREATE INDEX sqliteXcode ON sqliteXdemo(id)"),
        ("idx_widget_code", "widget", "CREATE INDEX idx_widget_code ON widget(code)"),
    ]
    assert rows(catalog, "SELECT name, sql FROM information_schema.main_schema "
                         "WHERE type='index' AND sql IS NULL") == [("sqlite_autoindex_widget_1", None)]


def test_main_trigger_and_index_scope(catalog):
    catalog.execute("SELECT isa()")
    assert declarations(catalog, "information_schema.triggers") == [("name", "TEXT", 0), ("sql", "TEXT", 0)]
    assert compare(catalog, "information_schema.triggers") == [
        ("widget_change", "CREATE TRIGGER widget_change AFTER UPDATE OF code ON widget BEGIN SELECT NEW.code; END"),
    ]
    for name in ("information_schema.indexes", "information_schema.triggers"):
        listed = compare(catalog, name)
        assert "temp_code" not in repr(listed) and "aux_code" not in repr(listed)


@pytest.mark.parametrize("name", ["information_schema.main_schema", "information_schema.tables", "information_schema.views", "information_schema.indexes", "information_schema.triggers"])
def test_denied_catalog_read_and_recovery(catalog, name):
    catalog.execute("SELECT isa()")
    catalog.execute("PRAGMA trusted_schema=OFF")
    catalog.execute(f"CREATE TEMP VIEW snapshot AS SELECT * FROM {name}")
    expected = compare(catalog, name)
    denied = []

    def authorizer(action, table, column, schema, source):
        if action == sqlite3.SQLITE_READ and schema == "main" and table in {"sqlite_schema", "sqlite_master"}:
            denied.append(column)
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK

    catalog.set_authorizer(authorizer)
    try:
        for source in (name, "snapshot"):
            denied.clear()
            with pytest.raises(sqlite3.DatabaseError) as error:
                rows(catalog, f"SELECT * FROM {source}")
            assert error.value.sqlite_errorcode == sqlite3.SQLITE_AUTH
            assert denied
    finally:
        catalog.set_authorizer(None)
    assert compare(catalog, name) == expected
    assert rows(catalog, "SELECT * FROM snapshot") == expected


def test_named_catalog_arguments(omit_autoactivation, catalog):
    catalog.execute("ATTACH ':memory:' AS _aux2")
    catalog.execute("CREATE TABLE _aux2.ordinary_name(id)")
    catalog.execute("""ATTACH ':memory:' AS "NULL" """)
    catalog.execute('CREATE TABLE "NULL".literal_name(id)')
    modules = rows(catalog, "PRAGMA module_list")
    assert modules.count(("infoschema_helper",)) == 1
    reference = "SELECT rowid, type, name, tbl_name, sql FROM {}.sqlite_schema ORDER BY type, tbl_name, name"
    for arguments, source in [
        ("", "main"), ("()", "main"), ("(nUlL)", "main"), ("('')", "main"),
        ("('   ')", "main"), ("(aux)", "aux"), ("(temp)", "temp"),
        ("(_aux2)", "_aux2"), ("('_aux2')", "_aux2"), ('("_aux2")', "_aux2"),
        ("(`_aux2`)", "_aux2"), ("([_aux2])", "_aux2"), ("('NULL')", '"NULL"'),
    ]:
        catalog.execute(f"CREATE VIRTUAL TABLE temp.named_catalog USING infoschema_helper{arguments}")
        assert declarations(catalog, "named_catalog") == [
            *declarations(catalog, "infoschema_helper"),
        ]
        assert rows(catalog, "SELECT * FROM temp.named_catalog") == rows(catalog, reference.format(source))
        catalog.execute("DROP TABLE temp.named_catalog")
    assert rows(catalog, "PRAGMA module_list").count(("infoschema_helper",)) == 1

    for arguments in (
        "(main + aux)", "('main' 'aux')", "(123)", "(aux$1)", "(caf\u00e9)",
        "('aux-db')", '("aux-db")', "(`aux-db`)", "([aux-db])", '("a""b")', "('123')", "(' aux ')",
    ):
        with pytest.raises(sqlite3.OperationalError, match="expected an optional schema name"):
            catalog.execute(f"CREATE VIRTUAL TABLE temp.rejected USING infoschema_helper{arguments}")

    catalog.execute("CREATE VIRTUAL TABLE temp.late_catalog USING infoschema_helper(late)")
    with pytest.raises(sqlite3.DatabaseError):
        rows(catalog, "SELECT * FROM temp.late_catalog")
    catalog.execute("ATTACH ':memory:' AS late")
    catalog.execute("CREATE TABLE late.available(id)")
    assert rows(catalog, "SELECT name FROM temp.late_catalog") == [("available",)]


def test_named_module_inventory(omit_autoactivation, db, open_db):
    expected = rows(db, "PRAGMA module_list")
    db.execute("CREATE VIRTUAL TABLE temp.module_inventory USING infoschema_helper(NULL, 'module_list')")
    assert rows(db, "PRAGMA module_list") == expected
    assert rows(db, "SELECT name FROM temp.module_inventory ORDER BY name") == sorted(expected)
    assert rows(db, "PRAGMA module_list") == expected
    assert declarations(db, "module_inventory") == [("name", "TEXT", 0)]

    db.execute("SELECT * FROM pragma_module_list LIMIT 0")
    assert rows(db, "SELECT name FROM temp.module_inventory WHERE name='pragma_module_list'") == [
        ("pragma_module_list",)
    ]
    assert ("pragma_module_list",) not in rows(open_db(), "PRAGMA module_list")

    with pytest.raises(sqlite3.OperationalError, match="module_list"):
        db.execute("CREATE VIRTUAL TABLE temp.rejected USING infoschema_helper(main, aux)")
    with pytest.raises(sqlite3.OperationalError, match="too many arguments"):
        rows(db, "SELECT * FROM temp.module_inventory('main')")

    def authorizer(action, name, argument, database, source):
        if action == sqlite3.SQLITE_PRAGMA and name == "module_list":
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK

    db.set_authorizer(authorizer)
    with pytest.raises(sqlite3.DatabaseError) as error:
        rows(db, "SELECT * FROM temp.module_inventory")
    assert error.value.sqlite_errorcode == sqlite3.SQLITE_AUTH
    db.set_authorizer(None)
    assert rows(db, "SELECT name FROM temp.module_inventory ORDER BY name") == sorted(
        rows(db, "PRAGMA module_list")
    )


@pytest.mark.parametrize("source", ["infoschema_helper", 'information_schema."~catalog"'])
def test_catalog_query_arguments(omit_autoactivation, catalog, source):
    if source == 'information_schema."~catalog"':
        assert rows(catalog, "SELECT isa()") == [(0,)]
    catalog.executescript("""
        ATTACH ':memory:' AS " spaced "" name ";
        CREATE TABLE " spaced "" name ".quoted_name(id);
        ATTACH ':memory:' AS "NULL";
        CREATE TABLE "NULL".literal_name(id);
    """)
    reference = "SELECT rowid, type, name, tbl_name, sql FROM {}.sqlite_schema ORDER BY type, tbl_name, name"
    main = rows(catalog, reference.format("main"))
    aux = rows(catalog, reference.format("aux"))
    assert rows(catalog, f"SELECT * FROM {source}()") == main
    assert declarations(catalog, source.replace('"', ""))[-1] == ("schema", "TEXT", 1)
    assert rows(catalog, f"SELECT * FROM {source} WHERE schema = ?", ("aux",)) == aux
    for argument, expected in [
        (None, main), ("", main), (" \t\n", main), ("aux", aux),
        (' spaced " name ', rows(catalog, reference.format('" spaced "" name "'))),
        ("NULL", rows(catalog, reference.format('"NULL"'))),
    ]:
        cursor = catalog.execute(f"SELECT * FROM {source}(?)", (argument,))
        assert [col[0] for col in cursor.description] == ["rowid", "type", "name", "tbl_name", "sql"]
        assert cursor.fetchall() == expected

    for argument in (3, 3.5, b"aux", "aux\x00other", "unattached"):
        with pytest.raises(sqlite3.OperationalError):
            rows(catalog, f"SELECT * FROM {source}(?)", (argument,))
    with pytest.raises(sqlite3.OperationalError, match="too many arguments"):
        rows(catalog, f"SELECT * FROM {source}('main', 'aux')")

    main_cursor = catalog.execute(f"SELECT * FROM {source}('main')")
    aux_cursor = catalog.execute(f"SELECT * FROM {source}('aux')")
    assert main_cursor.fetchone() == main[0]
    assert aux_cursor.fetchone() == aux[0]
    main_cursor.close()
    assert aux_cursor.fetchall() == aux[1:]
    assert rows(catalog, f"SELECT DISTINCT schema FROM {source}('aux')") == [("aux",)]
    assert rows(catalog, f"""
        WITH requested(schema) AS (VALUES ('main'), ('aux'))
        SELECT requested.schema, count(*)
        FROM requested JOIN {source}(requested.schema)
        GROUP BY requested.schema ORDER BY requested.schema
    """) == [("aux", len(aux)), ("main", len(main))]


@pytest.mark.parametrize("selector,kind,columns,ordering,exclude_internal", [
    ("tables", "table", ("name", "sql"), "name", True),
    ("views", "view", ("name", "sql"), "name", False),
    ("indexes", "index", ("name", "tbl_name", "sql"), "tbl_name, name", True),
    ("triggers", "trigger", ("name", "sql"), "name", False),
])
def test_typed_catalog_arguments(omit_autoactivation, catalog, selector, kind,
                                 columns, ordering, exclude_internal):
    catalog.execute(f"CREATE VIRTUAL TABLE temp.typed USING infoschema_helper(NULL, '{selector}')")
    catalog.execute(f"CREATE VIRTUAL TABLE temp.aux_typed USING infoschema_helper(aux, '{selector}')")
    assert declarations(catalog, "typed") == [
        *((name, "TEXT", 0) for name in columns), ("schema", "TEXT", 1)
    ]
    catalog.executescript("""
        ATTACH ':memory:' AS " a""b ";
        CREATE TABLE " a""b ".quoted_table(value);
        CREATE VIEW " a""b ".quoted_view AS SELECT value FROM quoted_table;
        CREATE INDEX " a""b ".quoted_index ON quoted_table(value);
        CREATE TRIGGER " a""b ".quoted_trigger AFTER INSERT ON quoted_table
        BEGIN SELECT 1; END;
    """)
    filters = " AND name NOT GLOB 'sqlite_*'" if exclude_internal else ""

    def expected(schema):
        quoted = '"' + schema.replace('"', '""') + '"'
        return rows(catalog, f"SELECT {', '.join(columns)} FROM {quoted}.sqlite_schema "
                             f"WHERE type=?{filters} ORDER BY {ordering}", (kind,))

    main = expected("main")
    assert rows(catalog, "SELECT * FROM temp.typed") == main
    assert rows(catalog, "SELECT * FROM temp.typed()") == main
    for argument in (None, "", "  ", "main", "temp", "aux", ' a"b '):
        selected = argument if argument and argument.strip() else "main"
        cursor = catalog.execute("SELECT * FROM temp.typed(?)", (argument,))
        assert tuple(x[0] for x in cursor.description) == columns
        assert cursor.fetchall() == expected(selected)
    assert rows(catalog, "SELECT * FROM temp.aux_typed()") == expected("aux")
    assert rows(catalog, "SELECT * FROM temp.aux_typed(NULL)") == main
    assert rows(catalog, "SELECT * FROM temp.typed WHERE schema = ?", ("aux",)) == expected("aux")

    for invalid in ("missing_schema", "aux\x00main", 1, b"aux"):
        with pytest.raises(sqlite3.OperationalError):
            rows(catalog, "SELECT * FROM temp.typed(?)", (invalid,))
    with pytest.raises(sqlite3.OperationalError, match="too many arguments"):
        rows(catalog, "SELECT * FROM temp.typed('main', 'aux')")

    assert rows(catalog, """
        WITH requested(schema) AS (VALUES ('main'), ('aux'))
        SELECT requested.schema, count(*)
        FROM requested JOIN temp.typed(requested.schema)
        GROUP BY requested.schema ORDER BY requested.schema
    """) == [("aux", len(expected("aux"))), ("main", len(main))]

    def authorizer(action, table, column, database, source):
        if action == sqlite3.SQLITE_READ and table in ("sqlite_master", "sqlite_schema") and database == "aux":
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK

    catalog.set_authorizer(authorizer)
    with pytest.raises(sqlite3.DatabaseError):
        rows(catalog, "SELECT * FROM temp.typed('aux')")
    catalog.set_authorizer(None)
    assert rows(catalog, "SELECT * FROM temp.typed('aux')") == expected("aux")


def test_catalog_query_argument_overrides_creation_default(omit_autoactivation, catalog):
    catalog.execute("CREATE VIRTUAL TABLE temp.named_catalog USING infoschema_helper(aux)")
    main = rows(catalog, "SELECT * FROM infoschema_helper('main')")
    aux = rows(catalog, "SELECT * FROM infoschema_helper('aux')")
    assert main != aux
    assert rows(catalog, "SELECT * FROM temp.named_catalog") == aux
    assert rows(catalog, "SELECT * FROM temp.named_catalog()") == aux
    for argument in ("main", None, " "):
        assert rows(catalog, "SELECT * FROM temp.named_catalog(?)", (argument,)) == main


@pytest.mark.parametrize("trusted", [0, 1], ids=["untrusted", "trusted"])
@pytest.mark.parametrize(
    "source",
    ["infoschema_helper", "infoschema_helper('')", "infoschema_helper(NULL)", "infoschema_helper('main')"],
    ids=["omitted", "empty", "null", "main"],
)
def test_direct_catalog_source_in_stored_views(omit_autoactivation, catalog, trusted, source):
    catalog.execute(f"PRAGMA trusted_schema={trusted}")
    catalog.execute("ATTACH ':memory:' AS information_schema")
    for schema in ("main", "information_schema"):
        catalog.execute(f"CREATE VIEW {schema}.catalog_view AS SELECT * FROM {source}")

    expected = rows(catalog, """
        SELECT rowid, type, name, tbl_name, sql
        FROM main.sqlite_schema
        ORDER BY type, tbl_name, name
    """)
    for schema in ("main", "information_schema"):
        assert rows(catalog, f"SELECT * FROM {schema}.catalog_view") == expected


@pytest.mark.parametrize("trusted", [0, 1])
def test_named_catalog_live_scans_and_authorizer(catalog, trusted):
    catalog.execute("SELECT isa()")
    catalog.execute(f"PRAGMA trusted_schema={trusted}")
    catalog.executescript("""
        CREATE VIRTUAL TABLE temp.named_catalog USING infoschema_helper(main);
        CREATE VIEW temp.named_view AS SELECT * FROM named_catalog;
    """)
    assert rows(catalog, "SELECT * FROM temp.named_view") == compare(catalog, "information_schema.main_schema")
    with pytest.raises(sqlite3.OperationalError, match="may not be modified"):
        catalog.execute("DELETE FROM temp.named_catalog")

    catalog.execute("SAVEPOINT catalog_change")
    catalog.execute("CREATE TABLE main.pending(id)")
    assert rows(catalog, "SELECT name FROM temp.named_view WHERE name='pending'") == [("pending",)]
    catalog.execute("ROLLBACK TO catalog_change")
    catalog.execute("RELEASE catalog_change")
    assert rows(catalog, "SELECT name FROM temp.named_view WHERE name='pending'") == []

    expected = rows(catalog, "SELECT * FROM temp.named_catalog")
    first = catalog.execute("SELECT * FROM temp.named_catalog")
    second = catalog.execute("SELECT * FROM temp.named_catalog")
    assert first.fetchone() == second.fetchone() == expected[0]
    first.close()
    assert second.fetchall() == expected[1:]

    def authorizer(action, table, column, schema, source):
        if action == sqlite3.SQLITE_READ and schema == "main" and table in {"sqlite_schema", "sqlite_master"}:
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK

    catalog.set_authorizer(authorizer)
    with pytest.raises(sqlite3.DatabaseError) as error:
        rows(catalog, "SELECT * FROM temp.named_view")
    assert error.value.sqlite_errorcode == sqlite3.SQLITE_AUTH
    catalog.set_authorizer(None)
    assert rows(catalog, "SELECT * FROM temp.named_view") == expected
