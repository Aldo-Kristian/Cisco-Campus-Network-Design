from topology_scene.iso import iso_project


def test_iso_project_origin():
    assert iso_project(0, 0) == (0.0, 0.0)


def test_iso_project_round_trip_anchor():
    p = iso_project(100, 0, 50)
    assert p[0] > 100 and p[1] < 0
