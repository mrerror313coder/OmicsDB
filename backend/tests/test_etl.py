from backend.scripts import etl


def test_compute_gc():
    assert etl.compute_gc("GCGC") == 100.0
    assert etl.compute_gc("ATAT") == 0.0
    assert etl.compute_gc("AGCT") == 50.0


def test_is_valid_dna():
    assert etl.is_valid_dna("ACGTN")
    assert not etl.is_valid_dna("ACGTX")
