from sentinel import state


def test_roundtrip(tmp_path):
    p = tmp_path / "seen.txt"
    assert state.load(p) == set()
    state.save({"b", "a"}, p)
    assert state.load(p) == {"a", "b"}
    assert p.read_text() == "a\nb\n"  # sorted, trailing newline


def test_load_missing_returns_empty(tmp_path):
    assert state.load(tmp_path / "nope.txt") == set()


def test_save_empty_writes_empty(tmp_path):
    p = tmp_path / "seen.txt"
    state.save(set(), p)
    assert p.read_text() == ""
    assert state.load(p) == set()
