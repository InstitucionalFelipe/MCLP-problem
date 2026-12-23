"""Pruebas de la función objetivo y de la verificación de restricciones."""

import numpy as np
import pytest

from mclp.evaluation import check_feasibility, evaluate, indices_from_binary, objective


@pytest.mark.parametrize(
    "sites, expected",
    [
        ([0, 2], 330.0),  # óptimo: cubre A, B, C, D, E
        ([0, 1], 290.0),  # cubre A, B, C, D
        ([1, 2], 230.0),  # cubre B, C, D, E
        ([1], 190.0),
        ([], 0.0),
    ],
)
def test_objective_known_values(toy_instance, sites, expected):
    assert objective(toy_instance, sites) == expected


def test_overlap_is_not_double_counted(toy_instance):
    # B, C y D quedan cubiertos dos veces con {0, 1, 2}; cada punto cuenta una sola vez.
    assert objective(toy_instance, [0, 1, 2]) == 330.0


def test_feasible_solution(toy_instance):
    report = check_feasibility(toy_instance, [2, 0])
    assert report.feasible
    assert report.violations == []


@pytest.mark.parametrize(
    "sites, fragment",
    [
        ([0], "exactamente p=2"),  # pocas instalaciones
        ([0, 1, 2], "exactamente p=2"),  # demasiadas
        ([0, 0], "repetidos"),  # sitio repetido
        ([0, 3], "fuera de rango"),  # índice inexistente
        ([-1, 0], "fuera de rango"),
        ([0.5, 1.0], "enteros"),
    ],
)
def test_infeasible_solutions(toy_instance, sites, fragment):
    report = check_feasibility(toy_instance, sites)
    assert not report.feasible
    assert any(fragment in v for v in report.violations)


def test_integral_floats_are_accepted(toy_instance):
    assert check_feasibility(toy_instance, np.array([0.0, 2.0])).feasible


def test_evaluate_reports_everything(toy_instance):
    ev = evaluate(toy_instance, [0, 1])
    assert ev.objective == 290.0
    assert ev.feasible
    assert ev.n_covered == 4
    assert ev.covered_fraction == pytest.approx(290 / 330)


def test_infeasible_solution_still_gets_objective(toy_instance):
    # El objetivo se informa aunque la solución sea infactible; la columna feasible lo marca.
    ev = evaluate(toy_instance, [0, 1, 2])
    assert ev.objective == 330.0
    assert not ev.feasible


def test_indices_from_binary():
    assert indices_from_binary([1, 0, 1]).tolist() == [0, 2]


def test_objective_matches_milp_definition_on_random_instance():
    """El objetivo coincide con sum_i a_i y_i usando y_i = min(1, sum_{j in N_i} x_j)."""
    from mclp.generators import UniformInstanceSpec, generate_uniform_instance

    rng = np.random.default_rng(7)
    inst = generate_uniform_instance(UniformInstanceSpec(60, 20, 5, 0.25), rng)
    sites = rng.choice(20, size=5, replace=False)
    x = np.zeros(inst.n_sites)
    x[sites] = 1
    y = np.minimum(1, inst.coverage.astype(float) @ x)  # restricción de cobertura activa
    assert objective(inst, sites) == pytest.approx(float(inst.weights @ y))
