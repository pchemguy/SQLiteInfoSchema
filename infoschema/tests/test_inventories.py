from contracts import compare, declarations


def test_database_list(db):
    assert declarations(db, "databases") == [(c, "", 0) for c in ("seq", "name", "file")]
    assert compare(db, "databases") == [(0, "main", "")]


def test_temp_and_attachment_are_connection_local(db, open_db, tmp_path):
    peer = open_db()
    path = tmp_path / "aux.sqlite"
    db.execute("CREATE TEMP TABLE scratch(value)")
    db.execute("ATTACH ? AS aux", (str(path),))
    assert compare(db, "databases") == [(0, "main", ""), (1, "temp", ""), (2, "aux", str(path))]
    assert compare(peer, "databases") == [(0, "main", "")]
    db.execute("DETACH aux")
    assert compare(db, "databases") == [(0, "main", ""), (1, "temp", "")]
    assert compare(peer, "databases") == [(0, "main", "")]
