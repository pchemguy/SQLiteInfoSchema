from contracts import compare, declarations


def test_database_list(db):
    assert declarations(db, "databases") == [(c, "", 0) for c in ("seq", "name", "file")]
    assert compare(db, "databases") == [(0, "main", "")]


def test_temp_and_attachment_are_connection_local(db, open_db, tmp_path):
    peer = open_db()
    path = tmp_path / "attached.sqlite"
    db.execute("CREATE TEMP TABLE scratch(value)")
    db.execute("ATTACH ? AS aux", (str(path),))
    assert compare(db, "databases") == [(0, "main", ""), (1, "temp", ""), (2, "aux", str(path))]
    assert compare(peer, "databases") == [(0, "main", "")]
    db.execute("DETACH aux")
    assert compare(db, "databases") == [(0, "main", ""), (1, "temp", "")]
    assert compare(peer, "databases") == [(0, "main", "")]


def test_collations_and_pragmas(db, open_db):
    peer = open_db()
    db.create_collation("LOCAL_SORT", lambda a, b: (a > b) - (a < b))
    assert declarations(db, "colls") == [("seq", "", 0), ("name", "", 0)]
    assert declarations(db, "pragmas") == [("name", "", 0)]
    assert "LOCAL_SORT" in dict(compare(db, "colls")).values()
    assert "LOCAL_SORT" not in dict(compare(peer, "colls")).values()
    for handle in (db, peer):
        assert ("database_list",) in compare(handle, "pragmas")


def test_module_registry(db):
    assert declarations(db, "mods") == [("name", "", 0)]
    names = {row[0] for row in compare(db, "mods")}
    assert {"funcs", "databases", "colls", "pragmas", "mods"} <= names


def test_real_compile_options(db):
    assert declarations(db, "comps") == [("name", "", 0), ("value", "", 0)]
    raw = [r[0] for r in db.execute("PRAGMA compile_options")]
    expected = sorted((text.partition("=")[0], text.partition("=")[2]) for text in raw)
    assert compare(db, "comps") == expected
    assert db.execute("SELECT DISTINCT typeof(name),typeof(value) FROM comps").fetchall() == [("text", "text")]


def test_compile_option_suffixes(db):
    # Supply controlled raw input to the actual backing statement on this handle.
    db.execute("CREATE TEMP TABLE pragma_compile_options(compile_options TEXT)")
    db.executemany("INSERT INTO pragma_compile_options VALUES(?)", [
        ("FLAG",), ("EMPTY=",), ("OPT=a=b",), ('QUOTED="a=b"',), ("MULTI===x",),
    ])
    assert db.execute("SELECT * FROM comps").fetchall() == [
        ("EMPTY", ""), ("FLAG", ""), ("MULTI", "==x"), ("OPT", "a=b"), ("QUOTED", '"a=b"'),
    ]
