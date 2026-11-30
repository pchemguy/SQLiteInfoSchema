from contracts import compare


INVENTORIES = ("databases", "funcs", "colls", "pragmas", "mods", "comps")


def test_inventories_on_two_connections(db, open_db):
    peer = open_db()
    db.execute("ATTACH ':memory:' AS aux")
    db.create_collation("LOCAL_SURFACE", lambda a, b: (a > b) - (a < b))
    for arity in (1, 2):
        db.create_function("surface_fn", arity, lambda *args: len(args))
    for handle in (db, peer):
        for name in INVENTORIES:
            compare(handle, name)
    assert db.execute("SELECT count(*) FROM funcs WHERE name='surface_fn'").fetchone() == (2,)
    assert peer.execute("SELECT count(*) FROM funcs WHERE name='surface_fn'").fetchone() == (0,)
