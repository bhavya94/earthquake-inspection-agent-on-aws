from quake_desk.quakes import find_quakes


def test_find_quakes_counts_every_quake_at_or_above_the_magnitude_largest_first():
    quakes = find_quakes(6.0, limit=100)
    # The committed snapshot has 14 of magnitude 6.0 or more; 3 of them are exactly 6.0.
    # The same count without Python: awk -F, 'NR > 1 && $3 >= 6' data/quakes.csv | wc -l
    assert len(quakes) == 14
    magnitudes = [quake["magnitude"] for quake in quakes]
    assert magnitudes == [7.4, 6.8, 6.8, 6.7, 6.7, 6.6, 6.5, 6.4, 6.4, 6.1, 6.1, 6.0, 6.0, 6.0]
    assert [quake["magnitude"] for quake in find_quakes(6.0, limit=3)] == [7.4, 6.8, 6.8]
