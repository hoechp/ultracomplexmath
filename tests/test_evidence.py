"""The fixed archive and a regenerated experiment answer different questions."""

import json

import pytest

from tools.check_evidence import ARCHIVE, check, source_paths
from tools.check_labs import compare


def test_archived_data_and_scope():
    index = json.loads(ARCHIVE.read_text(encoding="utf-8"))
    assert check(index) == {
        "reports": 8,
        "without_source_hashes": 3,
        "declared": 30,
        "verified_against_git": 0,
        "changed_at_review": 9,
    }
    assert source_paths({"source_sha256": {"core.py": "abc"}}) == {
        "src/ultracomplexmath/core.py": "abc"
    }
    index["reports"][0]["sha256"] = "0" * 64
    with pytest.raises(ValueError, match="changed"):
        check(index)


def test_decisions_are_compared_separately_from_display_precision():
    compare({"observation": 0.25000001}, {"observation": 0.25}, "impact-lab")
    with pytest.raises(ValueError, match="choice"):
        compare({"choice": "first"}, {"choice": "second"}, "impact-lab")
    with pytest.raises(ValueError, match="winding"):
        compare({"winding": 1}, {"winding": 0}, "field-loops")
    with pytest.raises(ValueError, match="wavelength"):
        compare({"wavelength": 530.01}, {"wavelength": 530}, "impact-lab")
