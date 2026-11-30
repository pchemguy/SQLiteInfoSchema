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
