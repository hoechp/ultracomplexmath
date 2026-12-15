"""Protect the import directions, retained shortcuts and source-compatible facade."""

import json
import sys
from graphlib import TopologicalSorter
from importlib import import_module

import ultracomplexmath as u
from tools.imports import API, GRAPH, exports, graph


def test_public_api_and_owners():
    owners = exports()
    assert owners == json.loads(API.read_text(encoding="utf-8"))
    names = []
    for owner, public in owners.items():
        module = import_module("ultracomplexmath." + owner)
        for name in public:
            assert getattr(module, name) is getattr(u, name)
            names.append(name)
    assert sorted(names) == sorted(u.__all__)
    assert len(set(names)) == len(names)
    assert u.solve_channels is sys.modules["ultracomplexmath.linalg"].solve_channels


def test_dependency_snapshot_and_permitted_adapters():
    current = graph()
    assert current == json.loads(GRAPH.read_text(encoding="utf-8"))
    early = {name: set(nodes["imports"]) for name, nodes in current.items()}
    assert set(TopologicalSorter(early).static_order()) == set(early)
    all_edges = {
        name: deps.union(current[name]["deferred_or_type_only"]) for name, deps in early.items()
    }
    # These are intentional local imports for compatibility, not layer dependencies.
    for source, target in [("core", "polar"), ("numbers", "expressions")]:
        assert target not in early[source]
        all_edges[source].remove(target)
    assert set(TopologicalSorter(all_edges).static_order()) == set(early)
    assert all_edges["core"] <= {"_dyadic", "_elementary"}
    assert all_edges["polar"] <= {"core", "_dyadic", "_elementary"}
    assert all_edges["_vectors"] <= {"core"}
    assert all_edges["numbers"] <= {"coordinates", "core", "_vectors"}


def test_geometry_vector_imports():
    from ultracomplexmath import _vectors, geometry

    for name in ("unit", "vector", "project", "scale", "dot"):
        assert getattr(geometry, name) is getattr(_vectors, name)


def test_numerical_higher_root_seed_without_exact_layer():
    import math
    from fractions import Fraction

    from ultracomplexmath import _dyadic

    def q(z):
        return u.ExactComplex(Fraction(z.real), Fraction(z.imag))

    for body, seed, n in (
        (complex(1.5e308, 1.5e308), 1.7e308j, 3),
        (complex(1e-310, -1e-310), 1e-312 - 2e-310j, 5),
        (1 + 1j, complex(1e300, -1e300), 11),
    ):
        value = u.Ultra.from_channels((body, seed), (body, seed))
        (root, tangent), _ = value.roots(n).at().channels()
        ref = q(root) * q(seed) / (n * q(body))
        assert tangent == complex(float(ref.real), float(ref.imag))
        assert math.isfinite(abs(tangent)) and tangent != 0
        assert _dyadic.root_seed(root, seed, body, n) == tangent
