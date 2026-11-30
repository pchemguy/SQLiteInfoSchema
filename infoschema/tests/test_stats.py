from contracts import compare, declarations, rows


KEYS = (
    "sqlite_version", "source_id", "schema_version", "application_id", "user_version",
    "journal_mode", "database_count", "function_count", "collation_count", "module_count",
    "pragma_count", "compile_option_count", "table_count", "view_count", "index_count", "trigger_count",
)
OBJECTS = {"table_count": "tables", "view_count": "views", "index_count": "indexes", "trigger_count": "triggers"}


def test_statistics_schema_rows_and_types(db):
    assert declarations(db, "stats") == [("name", "", 0), ("value", "", 0)]
    measured = compare(db, "stats")
    assert tuple(key for key, _ in measured) == KEYS
    text = {"sqlite_version", "source_id", "journal_mode"}
    assert rows(db, "SELECT typeof(name),typeof(value) FROM stats") == [
        ("text", "text" if key in text else "integer") for key in KEYS
    ]
    assert rows(db, "SELECT rowid FROM stats") == [(n,) for n in range(1, 17)]
    assert rows(db, "SELECT name FROM stats WHERE name='database_count' AND value='1'") == []
