from contracts import compare, declarations


def test_database_list(omit_autoactivation, db):
    assert declarations(db, "is_databases") == [(c, "", 0) for c in ("seq", "name", "file")]
    assert compare(db, "is_databases") == [(0, "main", "")]


def test_temp_and_attachment_are_connection_local(omit_autoactivation, db, open_db, tmp_path):
    peer = open_db()
    path = tmp_path / "attached.sqlite"
    db.execute("CREATE TEMP TABLE scratch(value)")
    db.execute("ATTACH ? AS aux", (str(path),))
    assert compare(db, "is_databases") == [(0, "main", ""), (1, "temp", ""), (2, "aux", str(path))]
    assert compare(peer, "is_databases") == [(0, "main", "")]
    db.execute("DETACH aux")
    assert compare(db, "is_databases") == [(0, "main", ""), (1, "temp", "")]
    assert compare(peer, "is_databases") == [(0, "main", "")]


def test_collations_and_pragmas(db, open_db):
    peer = open_db()
    db.create_collation("LOCAL_SORT", lambda a, b: (a > b) - (a < b))
    assert declarations(db, "is_colls") == [("seq", "", 0), ("name", "", 0)]
    assert declarations(db, "is_pragmas") == [("name", "", 0)]
    assert "LOCAL_SORT" in dict(compare(db, "is_colls")).values()
    assert "LOCAL_SORT" not in dict(compare(peer, "is_colls")).values()
    for handle in (db, peer):
        assert ("database_list",) in compare(handle, "is_pragmas")


def test_module_registry(db):
    assert declarations(db, "is_mods") == [("name", "", 0)]
    names = {row[0] for row in compare(db, "is_mods")}
    assert {"is_funcs", "is_databases", "is_colls", "is_pragmas", "is_mods"} <= names


def test_real_compile_options(db):
    assert declarations(db, "is_comps") == [("name", "", 0), ("value", "", 0)]
    raw = [r[0] for r in db.execute("PRAGMA compile_options")]
    expected = sorted((text.partition("=")[0], text.partition("=")[2]) for text in raw)
    assert compare(db, "is_comps") == expected
    assert db.execute("SELECT DISTINCT typeof(name),typeof(value) FROM is_comps").fetchall() == [("text", "text")]


def test_compile_option_suffixes(db):
    # Supply controlled raw input to the actual backing statement on this handle.
    db.execute("CREATE TEMP TABLE pragma_compile_options(compile_options TEXT)")
    db.executemany("INSERT INTO pragma_compile_options VALUES(?)", [
        ("FLAG",), ("EMPTY=",), ("OPT=a=b",), ('QUOTED="a=b"',), ("MULTI===x",),
    ])
    assert db.execute("SELECT * FROM is_comps").fetchall() == [
        ("EMPTY", ""), ("FLAG", ""), ("MULTI", "==x"), ("OPT", "a=b"), ("QUOTED", '"a=b"'),
    ]
