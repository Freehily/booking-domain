from sqlalchemy import text


def test_extensions_present(db):
    rows = db.execute(
        text("select extname from pg_extension where extname in ('postgis','citext','btree_gist')")
    ).fetchall()
    got = {r[0] for r in rows}
    assert {"postgis", "citext", "btree_gist"}.issubset(got)
