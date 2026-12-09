import sqlite3

import pytest


def test_default_and_live_collations(connection):
    db = connection()
    db.execute("PRAGMA trusted_schema = OFF")
    db.create_collation("CUSTOM", lambda a, b: (a > b) - (a < b))
    expected = db.execute("SELECT name FROM pragma_collation_list ORDER BY name").fetchall()
    assert db.execute("SELECT * FROM information_schema.collations").fetchall() == expected
    assert db.execute("SELECT * FROM infoschema_collations").fetchall() == expected


def test_detach_and_noop(connection):
    db = connection(manual=True)
    assert db.execute("SELECT isa('meta__demo', '9')").fetchone() == (None,)
    db.execute("SELECT * FROM meta__demo.collations9").fetchall()
    db.execute("SELECT isa('select', 'bad-suffix')")
    db.execute("DETACH meta__demo")
    db.execute("SELECT isa(NULL, '')")
    db.execute("SELECT * FROM information_schema.collations").fetchall()


@pytest.mark.parametrize("schema,suffix", [
    ("select", ""), ("9schema", ""), ("a-b", ""), ("a" * 19, ""),
    ("meta", "1234567"), ("meta", "foo.bar"), ("a\x00b", ""), (5, None),
])
def test_invalid_name_then_retry(connection, schema, suffix):
    db = connection(manual=True)
    with pytest.raises(sqlite3.DatabaseError):
        db.execute("SELECT isa(?, ?)", (schema, suffix)).fetchone()
    db.execute("SELECT isa('', 'abcdef')")
    db.execute("SELECT * FROM information_schema.collationsabcdef").fetchall()


def test_preserve_attachment(connection):
    db = connection(manual=True)
    db.execute("ATTACH ':memory:' AS occupied")
    db.execute("CREATE TABLE occupied.kept(x)")
    with pytest.raises(sqlite3.DatabaseError):
        db.execute("SELECT isa('occupied')")
    db.execute("SELECT * FROM occupied.kept").fetchall()
    db.execute("SELECT isa('_')")


def test_default_schema_collision_and_retry(monkeypatch, extension_path):
    # Reserve the default name before either activation path runs.
    monkeypatch.setenv("OMIT_INFOSCHEMA_AUTOACTIVATE", "1")
    db = sqlite3.connect(":memory:")
    try:
        db.execute("ATTACH ':memory:' AS information_schema")
        monkeypatch.delenv("OMIT_INFOSCHEMA_AUTOACTIVATE")
        if extension_path:
            db.enable_load_extension(True)

        def activate():
            if extension_path:
                db.load_extension(extension_path)
            else:
                db.execute("SELECT isa()")

        with pytest.raises(sqlite3.OperationalError, match="already in use"):
            activate()
        assert ("infoschema_collations",) not in db.execute("PRAGMA module_list").fetchall()
        db.execute("DETACH information_schema")
        activate()
        db.execute("SELECT * FROM information_schema.collations").fetchall()
    finally:
        db.close()


def test_fresh_activation_preserves_caller_savepoint(connection):
    db = connection(manual=True)
    db.execute("SAVEPOINT caller")
    with pytest.raises(sqlite3.DatabaseError, match="autocommit"):
        db.execute("SELECT isa('meta')")
    assert "meta" not in [row[1] for row in db.execute("PRAGMA database_list")]
    db.execute("RELEASE caller")
    db.execute("SELECT isa('meta')")
    db.execute("SAVEPOINT caller")
    db.execute("SELECT isa('ignored')")
    db.execute("ROLLBACK TO caller")
    db.execute("RELEASE caller")
    db.execute("SELECT * FROM meta.collations").fetchall()


def test_direct_only_and_arity(connection):
    db = connection()
    db.execute("PRAGMA trusted_schema = ON")
    db.execute("CREATE VIEW indirect AS SELECT isa()")
    with pytest.raises(sqlite3.DatabaseError, match="unsafe use"):
        db.execute("SELECT * FROM indirect")
    with pytest.raises(sqlite3.DatabaseError, match="two arguments"):
        db.execute("SELECT isa(NULL, NULL, NULL)")


def test_maximum_width_and_fresh_defaults(connection):
    db = connection(manual=True)
    name = "a" * 18
    db.execute("SELECT isa(?, 'ABC123')", (name,))
    db.execute(f"SELECT * FROM {name}.collationsABC123").fetchall()
    db.execute(f"DETACH {name}")
    db.execute("SELECT isa('restarted', NULL)")
    db.execute("SELECT * FROM restarted.collations").fetchall()
