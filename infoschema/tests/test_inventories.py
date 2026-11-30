from contracts import compare, declarations


def test_database_list(db):
    assert declarations(db, "databases") == [(c, "", 0) for c in ("seq", "name", "file")]
    assert compare(db, "databases") == [(0, "main", "")]
