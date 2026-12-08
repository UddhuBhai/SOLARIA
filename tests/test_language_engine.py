from solaria.language_engine import assign_petals, normalize_languages


def test_normalize_and_aliases():
    assert normalize_languages({"py": 3, "Python": 2, "JS": 5}) == {
        "javascript": 5.0,
        "python": 5.0,
    }


def test_weighted_allocation_is_exact_and_deterministic():
    first = assign_petals({"Python": 45, "JavaScript": 30, "CSS": 25}, 56)
    second = assign_petals({"Python": 45, "JavaScript": 30, "CSS": 25}, 56)
    assert first == second
    assert len(first) == 56
    assert first.count("python") == 25
    assert first.count("javascript") == 17
    assert first.count("css") == 14


def test_supported_languages_have_distinct_visual_motifs():
    from solaria.language_engine import IDENTITIES

    motifs = [identity.motif for identity in IDENTITIES.values()]
    assert len(motifs) == len(set(motifs))
