"""Pruebas de la representación de instancias y del cálculo de cobertura."""

import numpy as np
import pytest

from mclp.instance import MCLPInstance, coverage_from_coordinates


def test_dimensions(toy_instance):
    assert toy_instance.n_demand == 5
    assert toy_instance.n_sites == 3
    assert toy_instance.total_demand == 330


def test_coverage_from_coordinates_includes_boundary():
    # Distancia exactamente igual al radio: debe contar como cubierto (d_ij <= S).
    demand = np.array([[0.0, 0.0], [1.0, 0.0]])
    sites = np.array([[0.5, 0.0]])
    cov = coverage_from_coordinates(demand, sites, radius=0.5)
    assert cov[:, 0].tolist() == [True, True]
    cov = coverage_from_coordinates(demand, sites, radius=0.49)
    assert cov[:, 0].tolist() == [False, False]


def test_coverage_matches_explicit_distances():
    rng = np.random.default_rng(0)
    demand, sites = rng.random((40, 2)), rng.random((15, 2))
    cov = coverage_from_coordinates(demand, sites, radius=0.3)
    for i in range(40):
        for j in range(15):
            assert cov[i, j] == (np.linalg.norm(demand[i] - sites[j]) <= 0.3)


def test_instance_is_read_only(toy_instance):
    with pytest.raises(ValueError):
        toy_instance.weights[0] = 0
    with pytest.raises(ValueError):
        toy_instance.coverage[0, 0] = False


@pytest.mark.parametrize(
    "kwargs, message",
    [
        ({"weights": [1, -1], "coverage": [[True], [True]], "p": 1}, "no negativos"),
        ({"weights": [1, 2], "coverage": [[True]], "p": 1}, "forma"),
        ({"weights": [1, 2], "coverage": [[1], [0]], "p": 1}, "booleana"),
        ({"weights": [1, 2], "coverage": [[True], [True]], "p": 2}, "entre 1"),
        ({"weights": [1, 2], "coverage": [[True], [True]], "p": 0}, "entre 1"),
    ],
)
def test_invalid_instances_are_rejected(kwargs, message):
    kwargs["weights"] = np.asarray(kwargs["weights"], dtype=float)
    kwargs["coverage"] = np.asarray(kwargs["coverage"])
    with pytest.raises(ValueError, match=message):
        MCLPInstance(**kwargs)


def test_save_and_load_roundtrip(tmp_path):
    inst = MCLPInstance.from_coordinates(
        demand_xy=np.array([[0.1, 0.1], [0.9, 0.9]]),
        site_xy=np.array([[0.0, 0.0], [1.0, 1.0], [0.5, 0.5]]),
        weights=np.array([3.0, 7.0]),
        radius=0.2,
        p=2,
        name="roundtrip",
    )
    path = inst.save(tmp_path / "inst.npz")
    loaded = MCLPInstance.load(path)
    assert loaded.name == "roundtrip"
    assert loaded.p == 2
    assert loaded.radius == pytest.approx(0.2)
    np.testing.assert_array_equal(loaded.weights, inst.weights)
    np.testing.assert_array_equal(loaded.coverage, inst.coverage)
    np.testing.assert_array_equal(loaded.site_xy, inst.site_xy)
