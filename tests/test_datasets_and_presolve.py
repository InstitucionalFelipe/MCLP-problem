"""Pruebas de los lectores del benchmark (con archivos de juguete) y del presolve exacto."""

import numpy as np
import pytest

from mclp.datasets import wang_zhou as wz
from mclp.evaluation import objective
from mclp.generators import UniformInstanceSpec, generate_uniform_instance
from mclp.instance import EARTH_RADIUS_M, MCLPInstance, geo_distance_m
from mclp.presolve import reduce_instance

# ---------------------------------------------------------------- lectores


def test_family_prefixes():
    assert wz.family_of("Bronx3839") == "Maximo"  # no debe confundirse con Beasley ("B")
    assert wz.family_of("B700") == "Beasley"
    assert wz.family_of("BDS10000A") == "BDS"
    assert wz.family_of("GR150") == "G&R"
    with pytest.raises(ValueError):
        wz.family_of("XYZ1")


def test_read_coordinates_format(tmp_path):
    path = tmp_path / "SJC3.txt"
    path.write_text("3\t9999\tp\tS\r\n0\t0\t5\t\r\n3\t4\t7\t\r\n10\t0\t2\t\r\n", encoding="utf-8")
    inst = wz.read_raw("SJC3", path=path).to_instance(p=1, radius=5)
    assert inst.weights.tolist() == [5, 7, 2]
    # Nodo 0 a nodo 1: distancia 5 (borde incluido); nodo 0 a nodo 2: 10.
    assert inst.coverage[0].tolist() == [True, True, False]
    assert inst.n_sites == 3  # escenario I = J


def test_read_graph_uses_shortest_paths(tmp_path):
    # Camino 1 -2- 2 -2- 3 y arista directa 1-3 de largo 10: el camino mínimo 1->3 mide 4.
    path = tmp_path / "GR3.txt"
    path.write_text("3\t3\t0\t0\n1\t2\t2\t10\n2\t3\t2\t20\n1\t3\t10\t30\n", encoding="utf-8")
    raw = wz.read_raw("GR3", path=path)
    assert raw.weights.tolist() == [10, 20, 30]
    assert raw.distances[0, 2] == 4
    inst = raw.to_instance(p=1, radius=4)
    assert inst.coverage.all()


def test_read_bds_separates_sites_and_customers(tmp_path):
    path = tmp_path / "BDS2.txt"
    path.write_text(
        "2\t3\t\nF\t0\t0\t0\t1\nF\t1\t5\t5\t1\nC\t0\t0\t1\t10\nC\t1\t5\t4\t20\nC\t2\t9\t9\t30\n",
        encoding="utf-8",
    )
    inst = wz.read_raw("BDS2", path=path).to_instance(p=1, radius=1.5)
    assert inst.n_demand == 3 and inst.n_sites == 2
    assert inst.coverage.tolist() == [[True, False], [False, True], [False, False]]


def test_geo_distance_one_degree_latitude():
    d = geo_distance_m(np.array([[0.0, 0.0]]), np.array([[1.0, 0.0], [0.0, 0.0]]))
    assert d[0, 0] == pytest.approx(np.pi / 180 * EARTH_RADIUS_M, rel=1e-9)
    assert d[0, 1] == 0.0  # sin NaN por redondeo


def test_missing_file_message(tmp_path):
    with pytest.raises(FileNotFoundError, match="download_benchmark"):
        wz.instance_path("SJC324", data_dir=tmp_path)


# ---------------------------------------------------------------- presolve


def test_presolve_preserves_objective_of_every_solution():
    rng = np.random.default_rng(3)
    inst = generate_uniform_instance(UniformInstanceSpec(300, 25, 4, 0.1), rng)
    res = reduce_instance(inst)
    assert res.instance.n_demand < inst.n_demand
    for _ in range(200):
        sites = rng.choice(25, size=4, replace=False)
        assert objective(inst, sites) == pytest.approx(objective(res.instance, sites))
    assert res.instance.total_demand + res.uncoverable_demand == pytest.approx(inst.total_demand)


def test_presolve_counts():
    cov = np.array([[True, False], [True, False], [False, False], [False, True]])
    inst = MCLPInstance(np.array([1.0, 2.0, 4.0, 8.0]), cov, p=1)
    res = reduce_instance(inst)
    assert res.removed_uncoverable == 1
    assert res.merged_duplicates == 1
    assert res.uncoverable_demand == 4.0
    assert sorted(res.instance.weights.tolist()) == [3.0, 8.0]


# ---------------------------------------------------------------- datos reales (opcional)

PUBLISHED_SJC = [  # Pereira, Lorena y Senne (2010), óptimos con CPLEX
    ("SJC324", 20, 150, 7302),
    ("SJC324", 20, 200, 9670),
    ("SJC500", 40, 150, 13340),
    ("SJC818", 80, 200, 27945),
]


@pytest.mark.skipif(not (wz.DEFAULT_DATA_DIR / "data").exists(), reason="benchmark no descargado")
@pytest.mark.parametrize("stem, p, radius, published", PUBLISHED_SJC)
def test_milp_reproduces_published_sjc_optima(stem, p, radius, published):
    from mclp.algorithms.milp import solve_milp

    inst = wz.load_instance(stem, p, radius)
    out = solve_milp(inst, time_limit=120)
    assert out.is_optimal
    assert objective(inst, out.sites) == pytest.approx(published)
