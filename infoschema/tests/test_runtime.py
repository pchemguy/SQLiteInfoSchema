import sys


def test_fresh_python_connection(db, sqlite_runtime):
    db.execute("SELECT isa()")
    library, source_id = sqlite_runtime
    print(f"Python: {sys.executable}\nSQLite library: {library}\nSQLite source: {source_id}")
    assert db.execute("SELECT sqlite_source_id()").fetchone() == (source_id,)
    assert db.execute("SELECT name, narg FROM information_schema.functions WHERE name = 'abs'").fetchone() == ("abs", 1)
