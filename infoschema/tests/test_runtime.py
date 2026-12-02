import sys


def test_fresh_python_connection(db, sqlite_runtime):
    library, source_id = sqlite_runtime
    print(f"Python: {sys.executable}\nSQLite library: {library}\nSQLite source: {source_id}")
    assert db.execute("SELECT sqlite_source_id()").fetchone() == (source_id,)
    assert db.execute("SELECT name, narg FROM is__functions WHERE name = 'abs'").fetchone() == ("abs", 1)
