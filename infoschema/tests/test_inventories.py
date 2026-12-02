from contracts import compare, declarations


def test_database_list(omit_autoactivation, db):
    assert declarations(db, "is__databases") == [(c, "", 0) for c in ("seq", "name", "file")]
    assert compare(db, "is__databases") == [(0, "main", "")]


def test_temp_and_attachment_are_connection_local(omit_autoactivation, db, open_db, tmp_path):
    peer = open_db()
    path = tmp_path / "attached.sqlite"
    db.execute("CREATE TEMP TABLE scratch(value)")
    db.execute("ATTACH ? AS aux", (str(path),))
    assert compare(db, "is__databases") == [(0, "main", ""), (1, "temp", ""), (2, "aux", str(path))]
    assert compare(peer, "is__databases") == [(0, "main", "")]
    db.execute("DETACH aux")
    assert compare(db, "is__databases") == [(0, "main", ""), (1, "temp", "")]
    assert compare(peer, "is__databases") == [(0, "main", "")]


def test_collations_and_pragmas(db, open_db):
    peer = open_db()
    db.create_collation("LOCAL_SORT", lambda a, b: (a > b) - (a < b))
    assert declarations(db, "is__collations") == [("seq", "", 0), ("name", "", 0)]
    assert declarations(db, "is__pragmas") == [("name", "", 0)]
    assert "LOCAL_SORT" in dict(compare(db, "is__collations")).values()
    assert "LOCAL_SORT" not in dict(compare(peer, "is__collations")).values()
    for handle in (db, peer):
        assert ("database_list",) in compare(handle, "is__pragmas")


def test_module_registry(db):
    assert declarations(db, "is__modules") == [("name", "", 0)]
    names = {row[0] for row in compare(db, "is__modules")}
    assert {"is__functions", "is__databases", "is__collations", "is__pragmas", "is__modules"} <= names


def test_default_modules_view_filters_only_the_companion(db):
    db.execute("SELECT isa()").fetchone()
    names = compare(db, "is__modules")
    assert ("is__main_sqlite_schema",) in names
    assert ("is__modules",) in names
    expected = db.execute(
        "SELECT name FROM pragma_module_list WHERE name NOT GLOB 'is__*' ORDER BY name"
    ).fetchall()
    assert db.execute("SELECT * FROM information_schema.modules").fetchall() == expected
    count, native_count = db.execute(
        "SELECT (SELECT value FROM is__stats WHERE name='module_count'), "
        "(SELECT count(*) FROM pragma_module_list)"
    ).fetchone()
    assert count == native_count > len(expected)


def test_real_compile_options(db):
    assert declarations(db, "is__compile_options") == [("name", "", 0), ("value", "", 0)]
    raw = [r[0] for r in db.execute("PRAGMA compile_options")]
    expected = sorted((text.partition("=")[0], text.partition("=")[2]) for text in raw)
    assert compare(db, "is__compile_options") == expected
    assert db.execute("SELECT DISTINCT typeof(name),typeof(value) FROM is__compile_options").fetchall() == [("text", "text")]


def test_compile_option_suffixes(db):
    # Supply controlled raw input to the actual backing statement on this handle.
    db.execute("CREATE TEMP TABLE pragma_compile_options(compile_options TEXT)")
    db.executemany("INSERT INTO pragma_compile_options VALUES(?)", [
        ("FLAG",), ("EMPTY=",), ("OPT=a=b",), ('QUOTED="a=b"',), ("MULTI===x",),
    ])
    expected = [
        ("EMPTY", ""), ("FLAG", ""), ("MULTI", "==x"), ("OPT", "a=b"), ("QUOTED", '"a=b"'),
    ]
    assert db.execute("SELECT * FROM is__compile_options").fetchall() == expected
    db.execute("SELECT isa()").fetchone()
    assert db.execute("SELECT * FROM information_schema.compile_options").fetchall() == expected
