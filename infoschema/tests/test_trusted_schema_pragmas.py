"""Compare direct SQLite PRAGMAs with their use in attached-schema views."""

import sqlite3

import pytest


PRAGMAS = (
    "application_id",
    "collation_list",
    "compile_options",
    "database_list",
    "foreign_key_list",
    "function_list",
    "index_info",
    "index_list",
    "index_xinfo",
    "journal_mode",
    "module_list",
    "pragma_list",
    "table_info",
    "table_list",
    "table_xinfo",
    "user_version",
)


@pytest.mark.parametrize("pragma", PRAGMAS)
@pytest.mark.parametrize("create_trusted", [1, 0], ids=["create-trusted", "create-untrusted"])
def test_native_pragma_in_attached_view(omit_autoactivation, db, pragma, create_trusted):
    assert db.execute("PRAGMA database_list").fetchall() == [(0, "main", "")]
    assert db.execute("SELECT name FROM main.sqlite_schema").fetchall() == []
    db.execute("""ATTACH DATABASE ':memory:' AS "information-schema" """)

    source = f"pragma_{pragma}"
    for trusted in (1, 0):
        db.execute(f"PRAGMA trusted_schema = {trusted}")
        assert db.execute("PRAGMA trusted_schema").fetchone() == (trusted,)
        db.execute(f"PRAGMA {pragma}").fetchall()
        db.execute(f"SELECT * FROM {source}").fetchall()

    view = f'"information-schema"."{pragma}"'
    db.execute(f"PRAGMA trusted_schema = {create_trusted}")
    db.execute(f"CREATE VIEW {view} AS SELECT * FROM {source}")

    db.execute("PRAGMA trusted_schema = 0")
    with pytest.raises(sqlite3.OperationalError, match=rf'unsafe use of virtual table "{source}"'):
        db.execute(f"SELECT * FROM {view}").fetchall()

    db.execute("PRAGMA trusted_schema = 1")
    db.execute(f"SELECT * FROM {view}").fetchall()
