from sqlalchemy import text


def test_gist_index_on_geom(db):
    idx = db.execute(
        text("select indexname from pg_indexes where tablename='business_unit'")
    ).fetchall()
    names = {r[0] for r in idx}
    assert "idx_business_unit_geom" in names


def test_st_dwithin_query(db):
    # if there is no unit yet, insert a quick one
    db.execute(
        text(
            """
        insert into business (id, name) values (gen_random_uuid(), 'GeoCo') on conflict do nothing;
        with b as (select id from business order by created_at desc limit 1)
        insert into business_unit (id, business_id, name, unit_type, address_line1, city, postcode, country, tzid, geom)
        select gen_random_uuid(), b.id, 'Geo Branch', 'salon', '1 King St', 'Manchester','M2','UK','Europe/London',
               'SRID=4326;POINT(-2.244644 53.483959)' from b
        on conflict do nothing;
    """
        )
    )
    rows = db.execute(
        text(
            """
        select name
        from business_unit
        where ST_DWithin(geom::geography,
                         ST_SetSRID(ST_MakePoint(-2.244, 53.483), 4326)::geography,
                         5000)
    """
        )
    ).fetchall()
    assert len(rows) >= 1
    assert len(rows) >= 1
