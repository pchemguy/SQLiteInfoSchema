from contracts import compare, declarations, rows


def test_empty_tables(db):
    assert compare(db, "tables") == []


def test_main_tables(catalog):
    assert declarations(catalog, "tables") == [("name", "TEXT", 0), ("sql", "TEXT", 0)]
    listed = compare(catalog, "tables")
    assert [r[0] for r in listed] == ["sqliteXdemo", "widget"]
    assert listed[1][1] == "CREATE TABLE widget(id INTEGER PRIMARY KEY AUTOINCREMENT, code TEXT UNIQUE)"
    assert rows(catalog, "SELECT name FROM main.sqlite_schema WHERE name='sqlite_sequence'")


def test_main_views_and_transaction(catalog):
    assert declarations(catalog, "views") == [("name", "TEXT", 0), ("sql", "TEXT", 0)]
    expected = {name: compare(catalog, name) for name in ("tables", "views")}
    assert expected["views"] == [("widget_view", "CREATE VIEW widget_view AS SELECT code FROM widget")]
    assert "temp_code" not in repr(expected) and "aux_code" not in repr(expected)
    catalog.execute("SAVEPOINT ddl")
    catalog.execute("CREATE TABLE main.pending(id)")
    catalog.execute("CREATE VIEW main.pending_view AS SELECT id FROM pending")
    assert "pending" in dict(compare(catalog, "tables"))
    assert "pending_view" in dict(compare(catalog, "views"))
    catalog.execute("ROLLBACK TO ddl")
    catalog.execute("RELEASE ddl")
    for name in expected:
        assert compare(catalog, name) == expected[name]


def test_table_scan_positions(catalog):
    sql = "SELECT rowid,name FROM tables"
    expected = [(1, "sqliteXdemo"), (2, "widget")]
    assert rows(catalog, sql) == expected
    assert rows(catalog, sql + " WHERE name='widget'") == expected[1:]
    assert rows(catalog, "SELECT a.name,b.name FROM tables a JOIN tables b "
                         "ON b.rowid=a.rowid ORDER BY a.rowid") == [(n, n) for _, n in expected]
    first, second = catalog.execute(sql), catalog.execute(sql)
    assert first.fetchone() == second.fetchone() == expected[0]
    first.close()
    assert second.fetchall() == expected[1:]
    second.close()
    assert rows(catalog, sql) == expected


def test_explicit_and_automatic_indexes(catalog):
    assert declarations(catalog, "indexes") == [(n, "TEXT", 0) for n in ("name", "tbl_name", "sql")]
    listed = compare(catalog, "indexes")
    assert listed == [
        ("idx_widget_code", "widget", "CREATE INDEX idx_widget_code ON widget(code)"),
        ("sqlite_autoindex_widget_1", "widget", None),
    ]
    assert rows(catalog, "SELECT typeof(sql) FROM indexes WHERE sql IS NULL") == [("null",)]


def test_main_trigger_and_index_scope(catalog):
    assert declarations(catalog, "triggers") == [("name", "TEXT", 0), ("sql", "TEXT", 0)]
    assert compare(catalog, "triggers") == [
        ("widget_change", "CREATE TRIGGER widget_change AFTER UPDATE OF code ON widget BEGIN SELECT NEW.code; END"),
    ]
    for name in ("indexes", "triggers"):
        listed = compare(catalog, name)
        assert "temp_code" not in repr(listed) and "aux_code" not in repr(listed)
