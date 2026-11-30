from contracts import compare, declarations, rows


def test_empty_tables(db):
    assert compare(db, "tables") == []


def test_main_tables(catalog):
    assert declarations(catalog, "tables") == [("name", "TEXT", 0), ("sql", "TEXT", 0)]
    listed = compare(catalog, "tables")
    assert [r[0] for r in listed] == ["sqliteXdemo", "widget"]
    assert listed[1][1] == "CREATE TABLE widget(id INTEGER PRIMARY KEY AUTOINCREMENT, code TEXT UNIQUE)"
    assert rows(catalog, "SELECT name FROM main.sqlite_schema WHERE name='sqlite_sequence'")
